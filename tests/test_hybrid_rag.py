import pytest

from tavily import TavilyHybridClient


class FakeCollection:
    def __init__(self, search_indexes):
        self._search_indexes = search_indexes

    def list_search_indexes(self):
        return self._search_indexes


def test_missing_embeddings_field_error_names_index():
    collection = FakeCollection([
        {
            "name": "vector_index",
            "type": "vectorSearch",
            "latestDefinition": {
                "fields": [
                    {"path": "other_field", "type": "vector", "similarity": "cosine"}
                ]
            },
        }
    ])

    with pytest.raises(ValueError) as exc_info:
        TavilyHybridClient(
            api_key="tvly-test",
            db_provider="mongodb",
            collection=collection,
            index="vector_index",
            embedding_function=lambda texts, type: [],
            ranking_function=lambda query, documents, top_n: documents,
        )

    assert str(exc_info.value) == "Field 'embeddings' does not exist in index 'vector_index'."
