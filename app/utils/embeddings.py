from langchain_community.embeddings import HuggingFaceEmbeddings


class EmbeddingFactory:
    """
    Factory class to manage embedding models.
    Keeps embedding logic centralized and reusable.
    """

    @staticmethod
    def get_embeddings():
        """
        Returns embedding model instance.
        You can switch models here easily.
        """

        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )