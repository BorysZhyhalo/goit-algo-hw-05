import sys
from pathlib import Path
from timeit import repeat


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
ARTICLE_1 = BASE_DIR / "стаття 1.txt"
ARTICLE_2 = BASE_DIR / "стаття 2.txt"

REPEAT_COUNT = 3
NUMBER_OF_RUNS = 100


def boyer_moore_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0

    pattern_length = len(pattern)
    text_length = len(text)

    if pattern_length > text_length:
        return -1

    bad_char = {char: index for index, char in enumerate(pattern)}
    shift = 0

    while shift <= text_length - pattern_length:
        index = pattern_length - 1

        while index >= 0 and pattern[index] == text[shift + index]:
            index -= 1

        if index < 0:
            return shift

        mismatched_char = text[shift + index]
        shift += max(1, index - bad_char.get(mismatched_char, -1))

    return -1


def build_prefix_table(pattern: str) -> list[int]:
    prefix_table = [0] * len(pattern)
    prefix_length = 0
    index = 1

    while index < len(pattern):
        if pattern[index] == pattern[prefix_length]:
            prefix_length += 1
            prefix_table[index] = prefix_length
            index += 1
        elif prefix_length != 0:
            prefix_length = prefix_table[prefix_length - 1]
        else:
            prefix_table[index] = 0
            index += 1

    return prefix_table


def kmp_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0

    pattern_length = len(pattern)
    text_length = len(text)

    if pattern_length > text_length:
        return -1

    prefix_table = build_prefix_table(pattern)
    text_index = 0
    pattern_index = 0

    while text_index < text_length:
        if text[text_index] == pattern[pattern_index]:
            text_index += 1
            pattern_index += 1

        if pattern_index == pattern_length:
            return text_index - pattern_index

        if text_index < text_length and text[text_index] != pattern[pattern_index]:
            if pattern_index != 0:
                pattern_index = prefix_table[pattern_index - 1]
            else:
                text_index += 1

    return -1


def rabin_karp_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0

    pattern_length = len(pattern)
    text_length = len(text)

    if pattern_length > text_length:
        return -1

    base = 256
    modulus = 1_000_000_007
    highest_base_power = pow(base, pattern_length - 1, modulus)

    pattern_hash = 0
    window_hash = 0

    for index in range(pattern_length):
        pattern_hash = (pattern_hash * base + ord(pattern[index])) % modulus
        window_hash = (window_hash * base + ord(text[index])) % modulus

    for index in range(text_length - pattern_length + 1):
        if pattern_hash == window_hash:
            if text[index : index + pattern_length] == pattern:
                return index

        if index < text_length - pattern_length:
            window_hash = (
                (window_hash - ord(text[index]) * highest_base_power) * base
                + ord(text[index + pattern_length])
            ) % modulus

    return -1


def measure_search_time(search_function, text: str, pattern: str) -> float:
    measurements = repeat(
        lambda: search_function(text, pattern),
        repeat=REPEAT_COUNT,
        number=NUMBER_OF_RUNS,
    )
    return min(measurements) / NUMBER_OF_RUNS


def load_text(file_path: Path) -> str:
    for encoding in ("utf-8", "cp1251"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    raise UnicodeDecodeError(
        "utf-8/cp1251",
        b"",
        0,
        1,
        f"Cannot decode {file_path}",
    )


def run_experiment() -> list[dict[str, str | float]]:
    articles = [
        {
            "name": "Стаття 1",
            "text": load_text(ARTICLE_1),
            "existing_pattern": "алгоритми та структури даних",
            "missing_pattern": "ця тема трохи затягнута, але це треба принаймі розуміти, йой",
        },
        {
            "name": "Стаття 2",
            "text": load_text(ARTICLE_2),
            "existing_pattern": "рекомендаційної системи",
            "missing_pattern": "ця тема трохи затягнута, але це треба принаймі розуміти, йой",
        },
    ]

    algorithms = [
        ("Боєра-Мура", boyer_moore_search),
        ("Кнута-Морріса-Пратта", kmp_search),
        ("Рабіна-Карпа", rabin_karp_search),
    ]

    results = []

    for article in articles:
        patterns = [
            ("наявний", article["existing_pattern"]),
            ("вигаданий", article["missing_pattern"]),
        ]

        for pattern_type, pattern in patterns:
            for algorithm_name, algorithm_function in algorithms:
                execution_time = measure_search_time(
                    algorithm_function,
                    article["text"],
                    pattern,
                )
                results.append(
                    {
                        "article": article["name"],
                        "pattern_type": pattern_type,
                        "pattern": pattern,
                        "algorithm": algorithm_name,
                        "time": execution_time,
                    }
                )

    return results


def print_results(results: list[dict[str, str | float]]) -> None:
    print("| Текст | Тип підрядка | Алгоритм | Час, сек |")
    print("|---|---|---|---:|")

    for result in results:
        print(
            f"| {result['article']} | {result['pattern_type']} | "
            f"{result['algorithm']} | {result['time']:.8f} |"
        )


def print_fastest_algorithms(results: list[dict[str, str | float]]) -> None:
    articles = sorted({result["article"] for result in results})
    algorithms = sorted({result["algorithm"] for result in results})

    print("\nНайшвидші алгоритми за середнім часом:")
    for article in articles:
        average_times = {}
        for algorithm in algorithms:
            algorithm_times = [
                result["time"]
                for result in results
                if result["article"] == article and result["algorithm"] == algorithm
            ]
            average_times[algorithm] = sum(algorithm_times) / len(algorithm_times)

        fastest_algorithm = min(average_times, key=average_times.get)
        print(
            f"- {article}: {fastest_algorithm} "
            f"({average_times[fastest_algorithm]:.8f} сек)"
        )

    overall_average_times = {}
    for algorithm in algorithms:
        algorithm_times = [
            result["time"] for result in results if result["algorithm"] == algorithm
        ]
        overall_average_times[algorithm] = sum(algorithm_times) / len(algorithm_times)

    fastest_overall = min(overall_average_times, key=overall_average_times.get)
    print(
        "- Загалом: "
        f"{fastest_overall} "
        f"({overall_average_times[fastest_overall]:.8f} сек)"
    )


if __name__ == "__main__":
    experiment_results = run_experiment()
    print_results(experiment_results)
    print_fastest_algorithms(experiment_results)
