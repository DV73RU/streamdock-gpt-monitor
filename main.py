
from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.exceptions import CodexError


def main():
    try:
        client = CodexClient()
        parser = CodexUsageParser()

        response = client.get_usage()
        usage = parser.parse(response)

        print(f"Plan: {usage.plan_type}")
        print(f"Usage allowed: {usage.usage_allowed}")

        for name, limit in (
            ("5H", usage.five_hour),
            ("7D", usage.weekly),
        ):
            if limit is None:
                print(f"{name}: N/A")
                continue

            print(
                f"{name}: "
                f"{limit.remaining_percent:g}% remaining"
            )

            if limit.resets_at is not None:
                reset = limit.resets_at.astimezone()

                print(
                    f"Reset: {reset:%d.%m.%Y %H:%M}"
                )

        if usage.credits is None:
            balance = "N/A"
        elif usage.credits.unlimited:
            balance = "Unlimited"
        elif usage.credits.balance is None:
            balance = "N/A"
        else:
            balance = usage.credits.balance

        print(f"Credits: {balance}")
        print(
            f"Reset credits: "
            f"{usage.reset_credits if usage.reset_credits is not None else 'N/A'}"
        )

    except CodexError as error:
        print(f"ERROR: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
