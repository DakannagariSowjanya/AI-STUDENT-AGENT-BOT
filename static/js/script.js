console.log("SCRIPT.JS LOADED SUCCESSFULLY");

document.addEventListener(
    "DOMContentLoaded",
    () => {

        "use strict";


        /* =====================================================
           HELPER
        ===================================================== */

        const $ = id =>
            document.getElementById(id);


        /* =====================================================
           ELEMENTS
        ===================================================== */

        const messageInput =
            $("messageInput");

        const sendBtn =
            $("sendBtn");

        const messages =
            $("messages");

        const messagesInner =
            $("messagesInner");

        const emptyState =
            $("emptyState");

        const newChatBtn =
            $("newChatBtn");

        const chatHistory =
            $("chatHistory");

        const chatCount =
            $("chatCount");


        /* PDF */

        const pdfPanel =
            $("pdfPanel");

        const closePdfBtn =
            $("closePdfBtn");

        const documentsBtn =
            $("documentsBtn");

        const openDocumentsBtn =
            $("openDocumentsBtn");

        const pdfInput =
            $("pdfInput");

        const pdfList =
            $("pdfList");


        /* IMAGE */

        const imageBtn =
            $("imageBtn");

        const imageInput =
            $("imageInput");


        /* THEME */

        const themeBtn =
            $("themeBtn");


        /* MOBILE */

        const mobileMenu =
            $("mobileMenu");

        const closeSidebarBtn =
            $("closeSidebar");

        const sidebar =
            $("sidebar");

        const sidebarOverlay =
            $("sidebarOverlay");


        /* TOAST */

        const toast =
            $("toast");

        const toastMessage =
            $("toastMessage");

        const toastIcon =
            $("toastIcon");


        /* =====================================================
           STATE
        ===================================================== */

        let sending =
            false;

        let activeChatId =
            null;


        /* =====================================================
           EVENT HELPER
        ===================================================== */

        function on(
            element,
            event,
            handler
        ) {

            if (element) {

                element.addEventListener(
                    event,
                    handler
                );

            }

        }


        /* =====================================================
           TOAST
        ===================================================== */

        function showToast(
            message,
            type = "success"
        ) {

            if (
                !toast ||
                !toastMessage
            ) {

                return;

            }


            toastMessage.textContent =
                message;


            if (toastIcon) {

                toastIcon.textContent =
                    type === "error"
                        ? "!"
                        : "✓";


                toastIcon.style.color =
                    type === "error"
                        ? "#ff6b7d"
                        : "#43d69a";

            }


            toast.classList.add(
                "show"
            );


            clearTimeout(
                window.__toastTimer
            );


            window.__toastTimer =
                setTimeout(
                    () => {

                        toast.classList.remove(
                            "show"
                        );

                    },
                    2800
                );

        }


        /* =====================================================
           ESCAPE HTML
        ===================================================== */

        function escapeHtml(value) {

            const div =
                document.createElement(
                    "div"
                );


            div.textContent =
                value ?? "";


            return div.innerHTML;

        }


        /* =====================================================
           FORMAT TIME
        ===================================================== */

        function formatTime(value) {

            if (!value) {

                return "";

            }


            const date =
                new Date(value);


            if (
                Number.isNaN(
                    date.getTime()
                )
            ) {

                return "";

            }


            return date.toLocaleTimeString(
                [],
                {
                    hour: "2-digit",
                    minute: "2-digit"
                }
            );

        }


        /* =====================================================
           SCROLL
        ===================================================== */

        function scrollToBottom() {

            if (!messages) {

                return;

            }


            requestAnimationFrame(
                () => {

                    messages.scrollTop =
                        messages.scrollHeight;

                }
            );

        }


        /* =====================================================
           WELCOME SCREEN
        ===================================================== */

        function showWelcome() {

            if (emptyState) {

                emptyState.style.display =
                    "flex";

            }

        }


        function hideWelcome() {

            if (emptyState) {

                emptyState.style.display =
                    "none";

            }

        }


        function clearMessages() {

            if (!messagesInner) {

                return;

            }


            messagesInner.innerHTML =
                "";


            if (emptyState) {

                messagesInner.appendChild(
                    emptyState
                );

            }


            showWelcome();

        }


        /* =====================================================
           ADD MESSAGE
        ===================================================== */

        function addMessage(
            role,
            text,
            createdAt =
                new Date().toISOString()
        ) {

            if (!messagesInner) {

                return;

            }


            hideWelcome();


            const row =
                document.createElement(
                    "div"
                );


            row.className =
                `message-row ${
                    role === "user"
                        ? "user"
                        : "assistant"
                }`;


            const content =
                document.createElement(
                    "div"
                );


            content.className =
                "message-content";


            const avatar =
                document.createElement(
                    "div"
                );


            avatar.className =
                "message-avatar";


            avatar.textContent =
                role === "user"
                    ? "You"
                    : "✦";


            const body =
                document.createElement(
                    "div"
                );


            body.className =
                "message-body";


            const bubble =
                document.createElement(
                    "div"
                );


            bubble.className =
                "message-bubble";


            bubble.textContent =
                String(
                    text ?? ""
                );


            const time =
                document.createElement(
                    "div"
                );


            time.className =
                "message-time";


            time.textContent =
                formatTime(
                    createdAt
                );


            body.append(
                bubble,
                time
            );


            content.append(
                avatar,
                body
            );


            row.appendChild(
                content
            );


            messagesInner.appendChild(
                row
            );


            scrollToBottom();

        }


        /* =====================================================
           THINKING
        ===================================================== */

        function showThinking() {

            hideThinking();

            hideWelcome();


            if (!messagesInner) {

                return;

            }


            const row =
                document.createElement(
                    "div"
                );


            row.id =
                "thinkingMessage";


            row.className =
                "message-row assistant";


            row.innerHTML = `
                <div class="message-content">

                    <div class="message-avatar">
                        ✦
                    </div>

                    <div class="message-body">

                        <div class="thinking">

                            <span></span>
                            <span></span>
                            <span></span>

                        </div>

                    </div>

                </div>
            `;


            messagesInner.appendChild(
                row
            );


            scrollToBottom();

        }


        function hideThinking() {

            const thinking =
                $("thinkingMessage");


            if (thinking) {

                thinking.remove();

            }

        }


        /* =====================================================
           AUTO RESIZE
        ===================================================== */

        function autoResize() {

            if (!messageInput) {

                return;

            }


            messageInput.style.height =
                "auto";


            messageInput.style.height =
                `${Math.min(
                    messageInput.scrollHeight,
                    130
                )}px`;

        }


        /* =====================================================
           JSON RESPONSE HANDLER
        ===================================================== */

        async function parseJson(
            response
        ) {

            const contentType =
                response.headers.get(
                    "content-type"
                ) || "";


            if (
                !contentType.includes(
                    "application/json"
                )
            ) {

                if (
                    response.redirected ||
                    response.status === 401
                ) {

                    window.location.href =
                        "/login";


                    throw new Error(
                        "Your session has expired. Please sign in again."
                    );

                }


                throw new Error(
                    `Server returned an unexpected response. Status: ${response.status}`
                );

            }


            return response.json();

        }


        /* =====================================================
           SEND MESSAGE
        ===================================================== */

        async function sendMessage(
            providedMessage = null
        ) {

            console.log(
                "SEND MESSAGE FUNCTION STARTED"
            );


            if (
                sending ||
                !messageInput
            ) {

                return;

            }


            const message =
                (
                    providedMessage ??
                    messageInput.value
                ).trim();


            console.log(
                "MESSAGE:",
                message
            );


            if (!message) {

                messageInput.focus();

                return;

            }


            sending =
                true;


            if (sendBtn) {

                sendBtn.disabled =
                    true;

            }


            addMessage(
                "user",
                message
            );


            if (
                providedMessage === null
            ) {

                messageInput.value =
                    "";


                autoResize();

            }


            showThinking();


            try {

                console.log(
                    "SENDING REQUEST TO /chat"
                );


                const requestBody = {
                    message: message
                };


                if (activeChatId !== null) {

                    requestBody.chat_id =
                        activeChatId;

                }


                const response =
                    await fetch(
                        "/chat",
                        {

                            method:
                                "POST",

                            credentials:
                                "same-origin",

                            headers:
                                {

                                    "Content-Type":
                                        "application/json",

                                    "Accept":
                                        "application/json"

                                },

                            body:
                                JSON.stringify(
                                    requestBody
                                )

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                hideThinking();


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        data.reply ||
                        "Unable to send message."
                    );

                }


                activeChatId =
                    data.chat_id ??
                    activeChatId;


                addMessage(
                    "assistant",
                    data.reply ||
                    "I couldn't generate a response."
                );


                await loadChatSessions();


            } catch (error) {

                hideThinking();


                console.error(
                    "CHAT ERROR:",
                    error
                );


                addMessage(
                    "assistant",
                    `Something went wrong: ${error.message}`
                );


                showToast(
                    "Message failed",
                    "error"
                );

            } finally {

                sending =
                    false;


                if (sendBtn) {

                    sendBtn.disabled =
                        false;

                }


                if (messageInput) {

                    messageInput.focus();

                }

            }

        }


        /* =====================================================
           MESSAGE INPUT EVENTS
        ===================================================== */

        on(
            messageInput,
            "input",
            autoResize
        );


        on(
            messageInput,
            "keydown",
            event => {

                if (
                    event.key === "Enter" &&
                    !event.shiftKey
                ) {

                    event.preventDefault();

                    sendMessage();

                }

            }
        );


        on(
            sendBtn,
            "click",
            () => sendMessage()
        );


        /* =====================================================
           SUGGESTION CARDS
        ===================================================== */

        document
            .querySelectorAll(
                ".suggestion-card"
            )
            .forEach(
                card => {

                    on(
                        card,
                        "click",
                        () => {

                            const prompt =
                                card.dataset.prompt ||
                                card.dataset.message;


                            if (prompt) {

                                sendMessage(
                                    prompt
                                );

                            }

                        }
                    );

                }
            );


        /* =====================================================
           NEW CHAT
        ===================================================== */

        async function startNewChat() {

            if (sending) {

                showToast(
                    "Please wait for the current response.",
                    "error"
                );

                return;

            }


            if (newChatBtn) {

                newChatBtn.disabled =
                    true;

            }


            try {

                const response =
                    await fetch(
                        "/new_chat",
                        {

                            method:
                                "POST",

                            credentials:
                                "same-origin",

                            headers:
                                {
                                    "Accept":
                                        "application/json"
                                }

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        "Could not create a new chat."
                    );

                }


                activeChatId =
                    data.chat_id ??
                    null;


                clearMessages();


                await loadChatSessions();


                closeMobileSidebar();


                showToast(
                    "New chat started"
                );


                if (messageInput) {

                    messageInput.focus();

                }


            } catch (error) {

                console.error(
                    "NEW CHAT ERROR:",
                    error
                );


                showToast(
                    error.message ||
                    "Could not create chat.",
                    "error"
                );

            } finally {

                if (newChatBtn) {

                    newChatBtn.disabled =
                        false;

                }

            }

        }


        on(
            newChatBtn,
            "click",
            startNewChat
        );


        /* =====================================================
           LOAD CHAT SESSIONS
        ===================================================== */

        async function loadChatSessions() {

            if (!chatHistory) {

                return;

            }


            try {

                const response =
                    await fetch(
                        "/chat/sessions",
                        {

                            method:
                                "GET",

                            credentials:
                                "same-origin",

                            headers:
                                {
                                    "Accept":
                                        "application/json"
                                },

                            cache:
                                "no-store"

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        "Unable to load chats."
                    );

                }


                activeChatId =
                    data.active_chat_id ??
                    activeChatId;


                renderChatSessions(
                    data.sessions || [],
                    activeChatId
                );


            } catch (error) {

                console.error(
                    "HISTORY ERROR:",
                    error
                );


                chatHistory.innerHTML =
                    `
                    <div class="history-empty">
                        Unable to load conversations.
                    </div>
                    `;


                if (chatCount) {

                    chatCount.textContent =
                        "0";

                }

            }

        }


        /* =====================================================
           RENDER CHAT SESSIONS
        ===================================================== */

        function renderChatSessions(
            sessions,
            currentId
        ) {

            if (!chatHistory) {

                return;

            }


            chatHistory.innerHTML =
                "";


            if (chatCount) {

                chatCount.textContent =
                    String(
                        sessions.length
                    );

            }


            if (!sessions.length) {

                chatHistory.innerHTML =
                    `
                    <div class="history-empty">
                        No conversations yet.
                    </div>
                    `;

                return;

            }


            sessions.forEach(
                chat => {

                    const button =
                        document.createElement(
                            "button"
                        );


                    button.type =
                        "button";


                    button.className =
                        "history-item";


                    if (
                        Number(
                            chat.chat_id
                        ) ===
                        Number(
                            currentId
                        )
                    ) {

                        button.classList.add(
                            "active"
                        );

                    }


                    const title =
                        chat.title ||
                        "New conversation";


                    button.innerHTML =
                        `
                        <div class="history-item-title">
                            ${escapeHtml(title)}
                        </div>

                        <div class="history-item-time">
                            ${escapeHtml(
                                formatTime(
                                    chat.last_message_at ||
                                    chat.started_at
                                )
                            )}
                        </div>
                        `;


                    on(
                        button,
                        "click",
                        () => {

                            loadChatHistory(
                                chat.chat_id
                            );

                        }
                    );


                    chatHistory.appendChild(
                        button
                    );

                }
            );

        }


        /* =====================================================
           LOAD OLD CHAT
        ===================================================== */

        async function loadChatHistory(
            chatId
        ) {

            if (sending) {

                return;

            }


            try {

                const response =
                    await fetch(
                        `/chat/history/${encodeURIComponent(chatId)}`,
                        {

                            credentials:
                                "same-origin",

                            headers:
                                {
                                    "Accept":
                                        "application/json"
                                },

                            cache:
                                "no-store"

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        "Unable to load chat."
                    );

                }


                activeChatId =
                    data.chat_id ??
                    chatId;


                clearMessages();


                const history =
                    data.history ||
                    [];


                if (history.length) {

                    hideWelcome();


                    history.forEach(
                        message => {

                            addMessage(
                                message.role,
                                message.message,
                                message.created_at
                            );

                        }
                    );

                }


                await loadChatSessions();


                closeMobileSidebar();


                scrollToBottom();


            } catch (error) {

                console.error(
                    "LOAD CHAT ERROR:",
                    error
                );


                showToast(
                    error.message ||
                    "Could not load chat.",
                    "error"
                );

            }

        }


        /* =====================================================
           PDF PANEL
        ===================================================== */

        function openPdfPanel() {

            if (!pdfPanel) {

                return;

            }


            pdfPanel.classList.add(
                "show"
            );


            loadPdfs();

        }


        function closePdfPanel() {

            if (pdfPanel) {

                pdfPanel.classList.remove(
                    "show"
                );

            }

        }


        on(
            documentsBtn,
            "click",
            () => {

                openPdfPanel();

                closeMobileSidebar();

            }
        );


        on(
            openDocumentsBtn,
            "click",
            openPdfPanel
        );


        on(
            closePdfBtn,
            "click",
            closePdfPanel
        );


        /* =====================================================
           LOAD PDFS
        ===================================================== */

        async function loadPdfs() {

            if (!pdfList) {

                return;

            }


            try {

                const response =
                    await fetch(
                        "/pdfs",
                        {

                            credentials:
                                "same-origin",

                            headers:
                                {
                                    "Accept":
                                        "application/json"
                                }

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        "Unable to load PDFs."
                    );

                }


                const pdfs =
                    data.pdfs ||
                    [];


                pdfList.innerHTML =
                    "";


                if (!pdfs.length) {

                    pdfList.innerHTML =
                        `
                        <div class="empty-pdfs">
                            No PDFs uploaded yet.
                        </div>
                        `;

                    return;

                }


                pdfs.forEach(
                    pdf => {

                        const name =
                            typeof pdf === "string"
                                ? pdf
                                : (
                                    pdf.filename ||
                                    pdf.name ||
                                    "Document"
                                );


                        const item =
                            document.createElement(
                                "div"
                            );


                        item.className =
                            "pdf-item";


                        item.innerHTML =
                            `
                            <div class="pdf-icon">
                                📄
                            </div>

                            <div class="pdf-name">
                                ${escapeHtml(name)}
                            </div>

                            <button
                                class="pdf-delete"
                                type="button"
                                title="Delete PDF"
                            >
                                ×
                            </button>
                            `;


                        const deleteButton =
                            item.querySelector(
                                ".pdf-delete"
                            );


                        on(
                            deleteButton,
                            "click",
                            () => {

                                deletePdf(
                                    name
                                );

                            }
                        );


                        pdfList.appendChild(
                            item
                        );

                    }
                );


            } catch (error) {

                console.error(
                    "PDF LIST ERROR:",
                    error
                );


                pdfList.innerHTML =
                    `
                    <div class="empty-pdfs">
                        Unable to load PDFs.
                    </div>
                    `;

            }

        }


        /* =====================================================
           UPLOAD PDF
        ===================================================== */

        on(
            pdfInput,
            "change",
            async () => {

                const file =
                    pdfInput.files?.[0];


                if (!file) {

                    return;

                }


                if (
                    file.type !== "application/pdf" &&
                    !file.name.toLowerCase().endsWith(".pdf")
                ) {

                    showToast(
                        "Please select a valid PDF file.",
                        "error"
                    );


                    pdfInput.value =
                        "";

                    return;

                }


                const formData =
                    new FormData();


                formData.append(
                    "pdf",
                    file
                );


                showToast(
                    "Uploading PDF..."
                );


                try {

                    const response =
                        await fetch(
                            "/upload",
                            {

                                method:
                                    "POST",

                                credentials:
                                    "same-origin",

                                body:
                                    formData

                            }
                        );


                    const data =
                        await parseJson(
                            response
                        );


                    if (!response.ok) {

                        throw new Error(
                            data.message ||
                            "PDF upload failed."
                        );

                    }


                    pdfInput.value =
                        "";


                    showToast(
                        data.message ||
                        "PDF uploaded successfully"
                    );


                    await loadPdfs();


                } catch (error) {

                    console.error(
                        "PDF UPLOAD ERROR:",
                        error
                    );


                    showToast(
                        error.message ||
                        "PDF upload failed.",
                        "error"
                    );

                }

            }
        );


        /* =====================================================
           DELETE PDF
        ===================================================== */

        async function deletePdf(
            filename
        ) {

            try {

                const response =
                    await fetch(
                        `/delete_pdf/${encodeURIComponent(filename)}`,
                        {

                            method:
                                "DELETE",

                            credentials:
                                "same-origin",

                            headers:
                                {
                                    "Accept":
                                        "application/json"
                                }

                        }
                    );


                const data =
                    await parseJson(
                        response
                    );


                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        "Could not delete PDF."
                    );

                }


                showToast(
                    "PDF removed"
                );


                await loadPdfs();


            } catch (error) {

                console.error(
                    "DELETE PDF ERROR:",
                    error
                );


                showToast(
                    error.message ||
                    "Could not delete PDF.",
                    "error"
                );

            }

        }


        /* =====================================================
           IMAGE UPLOAD
        ===================================================== */

        on(
            imageBtn,
            "click",
            () => {

                if (
                    sending ||
                    !imageInput
                ) {

                    return;

                }


                imageInput.click();

            }
        );


        on(
            imageInput,
            "change",
            async () => {

                if (sending) {

                    imageInput.value =
                        "";

                    return;

                }


                const file =
                    imageInput.files?.[0];


                if (!file) {

                    return;

                }


                const allowedTypes =
                    [
                        "image/jpeg",
                        "image/png",
                        "image/webp"
                    ];


                if (
                    !allowedTypes.includes(
                        file.type
                    )
                ) {

                    showToast(
                        "Please select a JPG, PNG or WEBP image.",
                        "error"
                    );


                    imageInput.value =
                        "";

                    return;

                }


                sending =
                    true;


                if (sendBtn) {

                    sendBtn.disabled =
                        true;

                }


                const formData =
                    new FormData();


                formData.append(
                    "image",
                    file
                );


                if (
                    activeChatId !== null
                ) {

                    formData.append(
                        "chat_id",
                        activeChatId
                    );

                }


                addMessage(
                    "user",
                    `📷 Uploaded image: ${file.name}`
                );


                showThinking();


                try {

                    const response =
                        await fetch(
                            "/upload-image",
                            {

                                method:
                                    "POST",

                                credentials:
                                    "same-origin",

                                body:
                                    formData

                            }
                        );


                    const data =
                        await parseJson(
                            response
                        );


                    hideThinking();


                    if (!response.ok) {

                        throw new Error(
                            data.message ||
                            "Image processing failed."
                        );

                    }


                    activeChatId =
                        data.chat_id ??
                        activeChatId;


                    addMessage(
                        "assistant",
                        data.reply ||
                        "I couldn't analyze the image."
                    );


                    imageInput.value =
                        "";


                    await loadChatSessions();


                } catch (error) {

                    hideThinking();


                    console.error(
                        "IMAGE ERROR:",
                        error
                    );


                    addMessage(
                        "assistant",
                        `Image processing failed: ${error.message}`
                    );


                    showToast(
                        "Image processing failed",
                        "error"
                    );


                } finally {

                    sending =
                        false;


                    if (sendBtn) {

                        sendBtn.disabled =
                            false;

                    }


                    if (imageInput) {

                        imageInput.value =
                            "";

                    }

                }

            }
        );


        /* =====================================================
           THEME
        ===================================================== */

        function applyTheme(
            theme
        ) {

            document.documentElement.setAttribute(
                "data-theme",
                theme
            );


            document.body.classList.toggle(
                "light",
                theme === "light"
            );


            localStorage.setItem(
                "theme",
                theme
            );


            if (themeBtn) {

                themeBtn.textContent =
                    theme === "dark"
                        ? "☀"
                        : "☾";

            }

        }


        applyTheme(
            localStorage.getItem(
                "theme"
            ) || "dark"
        );


        on(
            themeBtn,
            "click",
            () => {

                const current =
                    document.documentElement.getAttribute(
                        "data-theme"
                    ) || "dark";


                applyTheme(
                    current === "dark"
                        ? "light"
                        : "dark"
                );

            }
        );


        /* =====================================================
           MOBILE SIDEBAR
        ===================================================== */

        function openMobileSidebar() {

            if (sidebar) {

                sidebar.classList.add(
                    "open"
                );

                sidebar.classList.add(
                    "mobile-open"
                );

            }


            if (sidebarOverlay) {

                sidebarOverlay.classList.add(
                    "show"
                );

            }

        }


        function closeMobileSidebar() {

            if (sidebar) {

                sidebar.classList.remove(
                    "open"
                );

                sidebar.classList.remove(
                    "mobile-open"
                );

            }


            if (sidebarOverlay) {

                sidebarOverlay.classList.remove(
                    "show"
                );

            }

        }


        on(
            mobileMenu,
            "click",
            openMobileSidebar
        );


        on(
            closeSidebarBtn,
            "click",
            closeMobileSidebar
        );


        on(
            sidebarOverlay,
            "click",
            closeMobileSidebar
        );


        /* =====================================================
           ESCAPE KEY
        ===================================================== */

        document.addEventListener(
            "keydown",
            event => {

                if (
                    event.key === "Escape"
                ) {

                    closeMobileSidebar();

                    closePdfPanel();

                }

            }
        );


        /* =====================================================
           INITIALIZE
        ===================================================== */

        autoResize();

        loadChatSessions();

        loadPdfs();


        console.log(
            "AI Student Assistant initialized successfully"
        );

    }
);