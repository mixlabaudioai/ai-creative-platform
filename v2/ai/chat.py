# v2/ai/chat.py

from ai.agent import Agent


def start_chat():

    agent = Agent()

    print()
    print("=" * 50)
    print(" AI Creative Platform V2 ")
    print("=" * 50)
    print()

    while True:

        prompt = input("You: ")

        if prompt.lower() == "exit":
            break

        response = agent.process(prompt)

        print()
        print("Assistant:")
        print(response)
        print()