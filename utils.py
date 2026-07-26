"""
Utility Functions
"""

import json


def print_header():

    print("=" * 60)
    print("         AI Healthcare Assistant")
    print("=" * 60)


def print_goodbye():

    print("\nThank you for using MediAssist AI.\n")


def print_json(data):

    print(json.dumps(data, indent=4))