from chatbot import Chatbot


def main():
    print("=" * 50)
    print("  EduScore Chat - Consulta de Notas")
    print("=" * 50)
    print('Digite "sair" para encerrar.\n')

    bot = Chatbot()

    if bot.usar_ollama:
        print("[Ollama detectado - NLP ativado]\n")
    else:
        print("[Ollama nao detectado - usando parser local]\n")

    while True:
        try:
            entrada = input("Voce: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAte mais! Bons estudos!")
            break

        if not entrada:
            continue

        resposta = bot.processar(entrada)
        print(f"Bot: {resposta}\n")

        if "Ate mais" in resposta or "Ate a proxima" in resposta or "Ate logo" in resposta:
            break


if __name__ == "__main__":
    main()
