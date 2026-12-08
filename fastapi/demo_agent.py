import argparse
import asyncio
import json
import uuid
from pathlib import Path

from agents import Runner, SQLiteSession
from agent import support_agent

SESSION_DB_PATH = Path(__file__).with_name("agent_sessions.db")
TRANSCRIPT_PATH = Path(__file__).with_name("conversation_demo.txt")
SESSION_ID = "cliente-demo"


def mensagens_parte_1(prediction_id: str) -> list[str]:
    return [
        "Hi! I was charged two times for my last purchase. Could you help me?",
        f"Você pode consultar a predição {prediction_id}? Quero saber o que ficou registrado nela.",
    ]


MENSAGENS_PARTE_2 = [
    "Voltei. Qual foi a classificação do problema que eu relatei antes?",
    "E qual era o id da predição que você consultou para mim e a intenção registrada nela?",
]


def _record_tool_activity(result, transcript_lines: list[str]) -> None:
    """Record actual function-tool results from this Runner.run execution."""
    for item in result.new_items:
        raw_item = getattr(item, "raw_item", None)

        if isinstance(raw_item, dict):
            item_type = raw_item.get("type")
            name = raw_item.get("name", "ferramenta")
            output = raw_item.get("output", "")
        else:
            item_type = getattr(raw_item, "type", None)
            name = getattr(raw_item, "name", "ferramenta")
            output = getattr(raw_item, "output", "")

        if item_type == "function_call":
            print(f"   Ferramenta chamada: {name}")
            transcript_lines.append(f"Ferramenta chamada: {name}")
        elif item_type == "function_call_output":
            try:
                parsed = json.loads(output) if isinstance(output, str) else output
                formatted = json.dumps(parsed, ensure_ascii=False, indent=2)
            except (TypeError, ValueError):
                formatted = str(output)

            transcript_lines.append("Retorno da ferramenta:")
            transcript_lines.append(formatted)


async def executar_parte(parte: int, prediction_id: str | None) -> None:
    session = SQLiteSession(SESSION_ID, SESSION_DB_PATH)

    if parte == 1:
        await session.clear_session()
        mensagens = mensagens_parte_1(prediction_id)
        transcript_lines = [
            "DEMONSTRAÇÃO - AGENTE DE ATENDIMENTO AO CLIENTE",
            "Integração: OpenAI Agents SDK (modelo via Groq) -> function_tools -> POST /classify e GET /predictions/{id}",
            f"Memória: SQLiteSession (session_id={SESSION_ID}, arquivo={SESSION_DB_PATH.name})",
            "",
            "PARTE 1 - primeira execução do programa",
        ]
    else:
        historico = await session.get_items()
        mensagens = MENSAGENS_PARTE_2
        transcript_lines = [
            "",
            "PARTE 2 - segunda execução do programa (novo processo, mesma sessão)",
            f"Itens recuperados do {SESSION_DB_PATH.name} antes do primeiro turno: {len(historico)}",
        ]
        print(f"Itens recuperados da sessão antes do primeiro turno: {len(historico)}")

    for turn_number, user_message in enumerate(mensagens, start=1):
        print(f"\n[Parte {parte} | Turno {turn_number}] Cliente: {user_message}")
        transcript_lines.append(f"Turno {turn_number} — Cliente: {user_message}")

        result = await Runner.run(support_agent, user_message, session=session)

        _record_tool_activity(result, transcript_lines)

        assistant_message = str(result.final_output)
        print(f"[Parte {parte} | Turno {turn_number}] Agente: {assistant_message}")
        transcript_lines.append(f"Turno {turn_number} — Agente: {assistant_message}")
        transcript_lines.append("")

    modo = "w" if parte == 1 else "a"
    with TRANSCRIPT_PATH.open(modo, encoding="utf-8") as arquivo:
        arquivo.write("\n".join(transcript_lines) + "\n")

    print(f"\nTranscrição salva em: {TRANSCRIPT_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Demonstra o agente com memória persistente (SQLiteSession) entre execuções."
    )
    parser.add_argument("--parte", type=int, choices=[1, 2], required=True)
    parser.add_argument("--prediction-id", type=str)
    args = parser.parse_args()

    if args.parte == 1:
        if not args.prediction_id:
            parser.error("--prediction-id é obrigatório na parte 1.")
        try:
            uuid.UUID(args.prediction_id)
        except ValueError:
            parser.error("--prediction-id precisa ser um UUID válido.")

    asyncio.run(executar_parte(args.parte, args.prediction_id))


if __name__ == "__main__":
    main()