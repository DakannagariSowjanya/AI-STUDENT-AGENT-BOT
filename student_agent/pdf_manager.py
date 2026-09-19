class PDFManager:

    def __init__(self):
        self.vectorstores = {}

    def add(self, filename, vectorstore):
        self.vectorstores[filename] = vectorstore

    def remove(self, filename):
        if filename in self.vectorstores:
            del self.vectorstores[filename]

    def get_all(self):
        return self.vectorstores

    def list(self):
        return list(self.vectorstores.keys())

    def clear(self):
        self.vectorstores.clear()