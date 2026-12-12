from time import perf_counter
from llm.manager import ModelManager
from unittest.mock import patch
from openai import RateLimitError
import httpx
from openai import AuthenticationError, PermissionDeniedError

from llm.manager import ModelManager

# error = RateLimitError(
#     "Rate limit exceeded",
#     response=httpx.Response(429, request=httpx.Request("POST", "https://example.com")),
#     body=None
# )

auth_error = AuthenticationError(
    "Invalid API key",
    response=httpx.Response(
        401,
        request=httpx.Request("POST", "https://example.com")
    ),
    body=None
)

permission_error = PermissionDeniedError(
    "Permission denied",
    response=httpx.Response(
        403,
        request=httpx.Request("POST", "https://example.com")
    ),
    body=None
)

manager = ModelManager()

with patch("llm.manager.cloud_chat", side_effect=[
    permission_error,
    "PERMISSION_FAILOVER_SUCCESS"
]) as mock_chat:
    result = manager.chat(
        messages=[{"role": "user", "content": "test"}],
        tools=[],
        num_predict=100
    )

    print("Result:", result)
    print("Calls:", mock_chat.call_count)
    print("Disabled:", manager.disabled_routes)

# manager = ModelManager()

# with patch("llm.manager.cloud_chat", side_effect=[
#     auth_error,
#     "FAILOVER_SUCCESS"
# ]) as mock_chat:
#     result = manager.chat(
#         messages=[{"role": "user", "content": "test"}],
#         tools=[],
#         num_predict=100
#     )

#     print("Result:", result)
#     print("Calls:", mock_chat.call_count)
#     print("Cooldown:", manager.cooldowns)
    
# print("\n--- SECOND REQUEST ---")

# with patch("llm.manager.cloud_chat", return_value="SECOND_SUCCESS") as mock_chat:
#     result = manager.chat(
#         messages=[{"role": "user", "content": "test again"}],
#         tools=[],
#         num_predict=100
#     )

#     print("Result:", result)
#     print("Calls:", mock_chat.call_count)

# manager.cooldowns.clear()

# print("\n--- THIRD REQUEST ---")

# with patch("llm.manager.cloud_chat", return_value="RECOVERED") as mock_chat:
#     result = manager.chat(
#         messages=[{"role": "user", "content": "test recovery"}],
#         tools=[],
#         num_predict=100
#     )

#     print("Result:", result)
#     print("Calls:", mock_chat.call_count)






# from time import perf_counter
# from llm.manager import ModelManager

# manager = ModelManager()

# start = perf_counter()

# response = manager.chat(
#     messages=[
#         {"role": "user", "content": "Ответь одним словом: готов"}
#     ],
#     tools=[],
#     num_predict=256
# )

# print(f"Response time: {perf_counter() - start:.3f} s")
# print(response)