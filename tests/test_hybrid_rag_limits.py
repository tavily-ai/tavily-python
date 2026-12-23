from unittest.mock import Mock

import pytest

from tavily.hybrid_rag.hybrid_rag import TavilyHybridClient


@pytest.fixture
def client():
    collection = Mock()
    collection.list_search_indexes.return_value = [{
        "name": "idx",
        "type": "vectorSearch",
        "latestDefinition": {"fields": [
            {"path": "embeddings", "type": "vector", "similarity": "cosine"}
        ]},
    }]
    collection.aggregate.return_value = []
    hybrid = TavilyHybridClient(
        "tvly-test", "mongodb", collection, "idx",
        embedding_function=Mock(return_value=[[0.1]]),
        ranking_function=Mock(side_effect=lambda query, docs, n: docs[:n]),
    )
    hybrid.tavily.search = Mock(return_value={
        "results": [{"content": "web result", "score": 0.9}]
    })
    return hybrid


def test_web_only_search_skips_local_query(client):
    results = client.search("query", max_local=0, max_foreign=1)

    client.embedding_function.assert_not_called()
    client.collection.aggregate.assert_not_called()
    assert results == [{"content": "web result", "score": 0.9, "origin": "foreign"}]


def test_both_sources_disabled(client):
    assert client.search("query", max_local=0, max_foreign=0) == []
    client.embedding_function.assert_not_called()
    client.collection.aggregate.assert_not_called()
    client.tavily.search.assert_not_called()
    client.ranking_function.assert_not_called()


def test_local_only_search(client):
    local = {"content": "local result", "score": 0.8, "origin": "local"}
    client.collection.aggregate.return_value = [local]

    assert client.search("query", max_local=1, max_foreign=0) == [local]
    client.embedding_function.assert_called_once_with(["query"], "search_query")
    assert client.collection.aggregate.call_args.args[0][0]["$vectorSearch"]["limit"] == 1
    client.tavily.search.assert_not_called()
