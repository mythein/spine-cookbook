"""Check that a Spine API key works and print whose it is.

    spine auth login            # once, or: export SPINE_API_KEY=mth_...
    python first_connection.py
"""

import sys

import spine


def main() -> int:
    try:
        client = spine.Client()
        me = client.whoami()
        balance = client.balance()
    except spine.AuthenticationError:
        print("The API key was rejected. Run `spine auth login` again.", file=sys.stderr)
        return 1
    except spine.SpineError as error:
        print(f"Could not connect: {error}", file=sys.stderr)
        return 1

    print(f"Connected to {client.base_url}")
    print(f"  user          {me.email}")
    print(f"  organization  {me.org_name}")
    print(f"  balance       {balance.usd:.2f} {balance.currency}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
