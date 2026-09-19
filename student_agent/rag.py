from .pdf_chunker import PDFChunker
from .embeddings import EmbeddingModel
from .vector_store import VectorStore


class RAGEngine:

    def __init__(self):

        self.chunker = PDFChunker()

        self.embedding_model = EmbeddingModel()

        self.vector_store = VectorStore()

        self.pdfs = []

        self.active_pdf = None


    # ==========================================================
    # LOAD PDF
    # ==========================================================

    def load_pdf(self, filename, pdf_text):

        if not filename:
            return False

        if not pdf_text or not pdf_text.strip():

            print(
                f"No readable text found in {filename}"
            )

            return False

        print(
            f"\nLoading PDF: {filename}"
        )

        # ------------------------------------------------------
        # Create chunks
        # ------------------------------------------------------

        chunks = self.chunker.chunk_text(
            pdf_text
        )

        chunks = [

            str(chunk).strip()

            for chunk in chunks

            if chunk and str(chunk).strip()

        ]

        if not chunks:

            print(
                f"No chunks created for {filename}"
            )

            return False

        print(
            f"Chunks Created: {len(chunks)}"
        )

        # ------------------------------------------------------
        # Create embeddings
        # ------------------------------------------------------

        embeddings = (
            self.embedding_model
            .embed_documents(
                chunks
            )
        )

        # ------------------------------------------------------
        # Add to vector store
        # ------------------------------------------------------

        self.vector_store.build_index(

            embeddings,

            chunks,

            filename,
        )

        # ------------------------------------------------------
        # Store PDF
        # ------------------------------------------------------

        if filename not in self.pdfs:

            self.pdfs.append(
                filename
            )

        # Most recently uploaded PDF becomes active

        self.active_pdf = filename

        print(
            f"{filename} indexed successfully!"
        )

        print(
            f"ACTIVE PDF: {self.active_pdf}"
        )

        return True


    # ==========================================================
    # GET ACTIVE PDF
    # ==========================================================

    def get_active_pdf(self):

        return self.active_pdf


    # ==========================================================
    # SET ACTIVE PDF
    # ==========================================================

    def set_active_pdf(self, filename):

        if filename in self.pdfs:

            self.active_pdf = filename

            print(
                f"ACTIVE PDF CHANGED TO: {filename}"
            )

            return True

        return False


    # ==========================================================
    # LIST PDFs
    # ==========================================================

    def list_pdfs(self):

        return list(
            self.pdfs
        )


    # ==========================================================
    # GET ALL CHUNKS FOR ONE PDF
    # ==========================================================

    def get_pdf_chunks(self, filename=None):

        if filename is None:

            filename = self.active_pdf

        if not filename:

            return []

        documents = getattr(

            self.vector_store,

            "documents",

            [],
        )

        sources = getattr(

            self.vector_store,

            "sources",

            [],
        )

        pdf_chunks = []

        for document, source in zip(
            documents,
            sources,
        ):

            if source == filename:

                if (
                    document
                    and str(document).strip()
                ):

                    pdf_chunks.append(
                        str(document).strip()
                    )

        return pdf_chunks


    # ==========================================================
    # GET FULL DOCUMENT
    #
    # IMPORTANT:
    # This method is INSIDE RAGEngine.
    # ==========================================================

    def get_full_document(self, filename=None):

        chunks = self.get_pdf_chunks(
            filename
        )

        if not chunks:

            return ""

        return "\n\n".join(
            chunks
        )


    # ==========================================================
    # ALTERNATIVE NAME
    #
    # Keeps compatibility with old code.
    # ==========================================================

    def get_full_pdf_text(self, filename=None):

        return self.get_full_document(
            filename
        )


    # ==========================================================
    # GET PDF SECTIONS
    #
    # Used for complete PDF explanation.
    # We use original chunks instead of randomly cutting
    # the PDF in the middle of a sentence.
    # ==========================================================

    def get_pdf_sections(

        self,

        filename=None,

        chunks_per_section=4,
    ):

        chunks = self.get_pdf_chunks(
            filename
        )

        if not chunks:

            return []

        sections = []

        current_section = []

        for chunk in chunks:

            current_section.append(
                chunk
            )

            if len(current_section) >= chunks_per_section:

                sections.append(

                    "\n\n".join(
                        current_section
                    )
                )

                current_section = []

        # Add remaining chunks

        if current_section:

            sections.append(

                "\n\n".join(
                    current_section
                )
            )

        return sections


    # ==========================================================
    # RETRIEVE RELEVANT CONTENT
    #
    # CRITICAL FIX:
    # NEVER fall back to another PDF.
    # ==========================================================

    def retrieve(

        self,

        question,

        filename=None,

        top_k=5,
    ):

        if self.vector_store.total_chunks() == 0:

            return ""

        if not question or not question.strip():

            return ""

        # ------------------------------------------------------
        # Use active PDF automatically
        # ------------------------------------------------------

        if filename is None:

            filename = self.active_pdf

        if not filename:

            return ""

        # ------------------------------------------------------
        # Create query embedding
        # ------------------------------------------------------

        question_embedding = (

            self.embedding_model
            .embed_text(
                question
            )
        )

        # ------------------------------------------------------
        # IMPORTANT FIX
        #
        # Search all available chunks so that chunks belonging
        # to the active PDF are available for filtering.
        #
        # We DO NOT search only top 5 globally and then
        # accidentally fall back to another PDF.
        # ------------------------------------------------------

        total_chunks = (
            self.vector_store
            .total_chunks()
        )

        search_count = max(
            total_chunks,
            top_k,
        )

        results = self.vector_store.search(

            question_embedding,

            top_k=search_count,
        )

        if not results:

            return ""

        # ------------------------------------------------------
        # STRICT PDF FILTER
        #
        # NEVER use another PDF as fallback.
        # ------------------------------------------------------

        filtered_results = []

        for item in results:

            source = item.get(
                "source",
                "",
            )

            if source == filename:

                filtered_results.append(
                    item
                )

        # If no result belongs to this PDF,
        # return nothing.

        if not filtered_results:

            print(
                f"No relevant chunks found "
                f"for active PDF: {filename}"
            )

            return ""

        # Only keep requested number

        filtered_results = (
            filtered_results[:top_k]
        )

        # ------------------------------------------------------
        # Build clean context
        # ------------------------------------------------------

        context_parts = []

        for number, item in enumerate(

            filtered_results,

            start=1,
        ):

            source = item.get(

                "source",

                filename,
            )

            text = item.get(

                "text",

                "",
            )

            if not text or not str(text).strip():

                continue

            context_parts.append(

                f"DOCUMENT {number}\n"

                f"SOURCE: {source}\n\n"

                f"CONTENT:\n"

                f"{str(text).strip()}"
            )

        if not context_parts:

            return ""

        context = (

            "\n\n"

            "====================================\n"

            "RETRIEVED PDF INFORMATION\n"

            "====================================\n\n"

            + "\n\n".join(
                context_parts
            )

            +

            "\n\n"

            "===================================="
        )

        return context


    # ==========================================================
    # DELETE PDF
    # ==========================================================

    def delete_pdf(self, filename):

        if filename not in self.pdfs:

            return False

        documents = getattr(

            self.vector_store,

            "documents",

            [],
        )

        sources = getattr(

            self.vector_store,

            "sources",

            [],
        )

        remaining_documents = []

        remaining_sources = []

        for document, source in zip(

            documents,

            sources,
        ):

            if source != filename:

                remaining_documents.append(
                    document
                )

                remaining_sources.append(
                    source
                )

        # Remove from PDF list

        self.pdfs.remove(
            filename
        )

        # Clear vector store

        self.vector_store.clear()

        # Rebuild remaining PDFs

        if remaining_documents:

            source_groups = {}

            for document, source in zip(

                remaining_documents,

                remaining_sources,
            ):

                if source not in source_groups:

                    source_groups[source] = []

                source_groups[source].append(
                    document
                )

            for source, source_documents in (
                source_groups.items()
            ):

                embeddings = (

                    self.embedding_model
                    .embed_documents(
                        source_documents
                    )
                )

                self.vector_store.build_index(

                    embeddings,

                    source_documents,

                    source,
                )

        # Update active PDF

        if self.active_pdf == filename:

            if self.pdfs:

                self.active_pdf = (
                    self.pdfs[-1]
                )

            else:

                self.active_pdf = None

        return True


    # ==========================================================
    # CLEAR ALL PDFs
    # ==========================================================

    def clear(self):

        self.vector_store.clear()

        self.pdfs.clear()

        self.active_pdf = None


    # ==========================================================
    # TOTAL CHUNKS
    # ==========================================================

    def total_chunks(self):

        return (

            self.vector_store
            .total_chunks()
        )


    # ==========================================================
    # TOTAL PDFs
    # ==========================================================

    def total_pdfs(self):

        return len(
            self.pdfs
        )