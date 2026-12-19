import time

from tenacity import (
    retry,
    stop_after_attempt,
    wait_fixed,
    retry_if_exception_type
)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(1),
    retry=retry_if_exception_type(Exception),
    reraise=True
)
def generate_answer(message: str, history=None):
    """
    Mock LLM service.
    Replace this function with your actual LLM call later.
    """

    if not message.strip():
        raise ValueError("Empty message")

    answer = f"Assistant response: {message}"

    return answer


def count_tokens(text: str) -> int:
    """
    Approximate token count for demonstration.
    For production LLM usage, use the model's actual usage metadata.
    """

    return len(text.split())


def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    """
    Example pricing:
    Input: $0.15 per million tokens
    Output: $0.60 per million tokens
    """

    input_cost = input_tokens * 0.15 / 1_000_000

    output_cost = output_tokens * 0.60 / 1_000_000

    return input_cost + output_cost


def stream_text(text: str):
    """
    Stream the generated answer in chunks.
    """

    words = text.split()

    for index, word in enumerate(words):
        chunk = word if index == 0 else " " + word

        yield chunk

        time.sleep(0.05)