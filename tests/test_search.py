import asyncio

dummy_response = {
        "query": "What is Tavily?",
        "follow_up_questions": None,
        "answer": None,
        "images": [],
        "results": [
            {
                "title": "Tavily",
                "url": "https://tavily.com",
                "content": "Connect Your LLM to the Web Empowering your AI applications with " \
                           "real-time, accurate search results tailored for LLMs and RAG.",
                "score": 0.99,
                "raw_content": None
            }
        ],
        "response_time": 1.5
    }

def validate_default(request, response):
    assert request.method == "POST"
    assert request.url == "https://api.tavily.com/search"
    assert request.headers["Authorization"] == "Bearer tvly-test"
    assert request.headers["X-Client-Source"] == "tavily-python"
    assert request.json().get('query') == "What is Tavily?"
    assert response == dummy_response

def validate_specific(request, response):
    assert request.method == "POST"
    assert request.url == "https://api.tavily.com/search"
    assert request.headers["Authorization"] == "Bearer tvly-test"
    assert request.headers["X-Client-Source"] == "tavily-python"
    assert request.timeout == 10

    request_json = request.json()
    for key, value in {
        "query": "What is Tavily?",
        "search_depth": "advanced",
        "topic": "news",
        "days": 5,
        "max_results": 10,
        "include_domains": ["tavily.com"],
        "exclude_domains": ["example.com"],
        "include_answer": "advanced",
        "include_raw_content": True,
        "include_images": True,
        "exact_match": True
    }.items():
        assert request_json.get(key) == value

    assert response == dummy_response

def test_sync_search_defaults(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    response = sync_client.search("What is Tavily?")
    request = sync_interceptor.get_request()
    validate_default(request, response)

def test_sync_search_specific(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    response = sync_client.search(
        "What is Tavily?",
        search_depth="advanced",
        topic="news",
        days=5,
        max_results=10,
        include_domains=["tavily.com"],
        exclude_domains=["example.com"],
        include_answer="advanced",
        include_raw_content=True,
        include_images=True,
        exact_match=True,
        timeout=10
    )

    request = sync_interceptor.get_request()
    validate_specific(request, response)

def test_async_search_defaults(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    response = asyncio.run(async_client.search("What is Tavily?"))
    request = async_interceptor.get_request()
    validate_default(request, response)

def test_async_search_specific(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    response = asyncio.run(async_client.search(
        "What is Tavily?",
        search_depth="advanced",
        topic="news",
        days=5,
        max_results=10,
        include_domains=["tavily.com"],
        exclude_domains=["example.com"],
        include_answer="advanced",
        include_raw_content=True,
        include_images=True,
        exact_match=True,
        timeout=10
    ))

    request = async_interceptor.get_request()
    validate_specific(request, response)

def test_sync_search_exact_match_not_sent_by_default(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?")
    request = sync_interceptor.get_request()
    assert "exact_match" not in request.json()

def test_sync_search_exact_match_true(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", exact_match=True)
    request = sync_interceptor.get_request()
    assert request.json()["exact_match"] is True

def test_sync_search_exact_match_false(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", exact_match=False)
    request = sync_interceptor.get_request()
    assert request.json()["exact_match"] is False

def test_async_search_exact_match_not_sent_by_default(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?"))
    request = async_interceptor.get_request()
    assert "exact_match" not in request.json()

def test_async_search_exact_match_true(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", exact_match=True))
    request = async_interceptor.get_request()
    assert request.json()["exact_match"] is True

def test_async_search_exact_match_false(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", exact_match=False))
    request = async_interceptor.get_request()
    assert request.json()["exact_match"] is False

def test_sync_search_exact_match_query_quotes_escaped_in_payload(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search('"John Smith" CEO Acme Corp', exact_match=True)
    request = sync_interceptor.get_request()
    # The raw JSON payload should have escaped quotes for the quoted phrase
    assert r'\"John Smith\"' in request.body
    # But the parsed query should preserve the original quotes
    assert request.json()["query"] == '"John Smith" CEO Acme Corp'

def test_async_search_exact_match_query_quotes_escaped_in_payload(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search('"John Smith" CEO Acme Corp', exact_match=True))
    request = async_interceptor.get_request()
    assert r'\"John Smith\"' in request.body
    assert request.json()["query"] == '"John Smith" CEO Acme Corp'

def test_sync_search_fetch_timeout_cache_fallback_not_sent_by_default(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?")
    request = sync_interceptor.get_request()
    assert "fetch_timeout" not in request.json()
    assert "cache_fallback" not in request.json()

def test_sync_search_fetch_timeout_cache_fallback(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", fetch_timeout=15, cache_fallback=True)
    request = sync_interceptor.get_request()
    assert request.json()["fetch_timeout"] == 15
    assert request.json()["cache_fallback"] is True

def test_async_search_fetch_timeout_cache_fallback_not_sent_by_default(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?"))
    request = async_interceptor.get_request()
    assert "fetch_timeout" not in request.json()
    assert "cache_fallback" not in request.json()

def test_async_search_fetch_timeout_cache_fallback(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", fetch_timeout=15, cache_fallback=True))
    request = async_interceptor.get_request()
    assert request.json()["fetch_timeout"] == 15
    assert request.json()["cache_fallback"] is True

def test_sync_search_language_not_sent_by_default(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?")
    request = sync_interceptor.get_request()
    assert "language" not in request.json()
    assert "filter_by_language" not in request.json()

def test_sync_search_language(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", language="french", filter_by_language=True)
    request = sync_interceptor.get_request()
    assert request.json()["language"] == "french"
    assert request.json()["filter_by_language"] is True

def test_async_search_language_not_sent_by_default(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?"))
    request = async_interceptor.get_request()
    assert "language" not in request.json()
    assert "filter_by_language" not in request.json()

def test_async_search_language(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", language="french", filter_by_language=True))
    request = async_interceptor.get_request()
    assert request.json()["language"] == "french"
    assert request.json()["filter_by_language"] is True

def test_sync_search_language_only_no_filter(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", language="french")
    request = sync_interceptor.get_request()
    assert request.json()["language"] == "french"
    assert "filter_by_language" not in request.json()

def test_async_search_language_only_no_filter(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", language="french"))
    request = async_interceptor.get_request()
    assert request.json()["language"] == "french"
    assert "filter_by_language" not in request.json()

def test_sync_search_max_age_hours_not_sent_by_default(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?")
    request = sync_interceptor.get_request()
    assert "max_age_hours" not in request.json()
    assert "max_hours" not in request.json()

def test_sync_search_max_age_hours(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", max_age_hours=24)
    request = sync_interceptor.get_request()
    assert request.json()["max_age_hours"] == 24

def test_sync_search_legacy_max_hours_passes_through(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", max_hours=24)
    request = sync_interceptor.get_request()
    assert request.json()["max_hours"] == 24

def test_async_search_max_age_hours(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", max_age_hours=24))
    request = async_interceptor.get_request()
    assert request.json()["max_age_hours"] == 24

def test_async_search_legacy_max_hours_passes_through(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    asyncio.run(async_client.search("What is Tavily?", max_hours=24))
    request = async_interceptor.get_request()
    assert request.json()["max_hours"] == 24

def test_sync_search_timeout_none(sync_interceptor, sync_client):
    """timeout=None means no client-side timeout, as with extract()/research()."""
    sync_interceptor.set_response(200, json=dummy_response)
    response = sync_client.search("What is Tavily?", timeout=None)
    request = sync_interceptor.get_request()
    assert request.timeout is None
    assert response == dummy_response

def test_async_search_timeout_none(async_interceptor, async_client):
    async_interceptor.set_response(200, json=dummy_response)
    response = asyncio.run(async_client.search("What is Tavily?", timeout=None))
    request = async_interceptor.get_request()
    assert request.timeout is None
    assert response == dummy_response

def test_sync_search_timeout_still_clamped(sync_interceptor, sync_client):
    sync_interceptor.set_response(200, json=dummy_response)
    sync_client.search("What is Tavily?", timeout=999)
    request = sync_interceptor.get_request()
    assert request.timeout == 120
