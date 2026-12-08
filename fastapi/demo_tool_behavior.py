import argparse
import asyncio
import json
import uuid
from pathlib import Path

from agents import Runner
from agent import (
    support_agent,
    support_agent_stop_on_first_tool,
    support_agent_tool_choice,
)

TRANSCRIPT_PATH = Path(__file__).with_name("tool_behavior_demo.txt")

MENSAGEM_A = "My internet keeps disconnecting every hour since yesterday. Can you classify my ticket?"


def mensagem_b(prediction_id: str) -> str:
    return (
        "My order arrived damaged and I want a refund. "
        f"Para referência, minha predição anterior tem o id {prediction_id}."
    )


def _ferramentas_chamadas(result) -> tuple[list[str], list[str]]:
    chamadas = []
    retornos = []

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
            chamadas.append(name)
        elif item_type == "function_call_output":
            try:
                parsed = json.loads(output) if isinstance(output, str) else output
                retornos.append(json.dumps(parsed, ensure_ascii=False))
            except (TypeError, ValueError):
                retornos.append(str(output))

    return chamadas, retornos


async def executar(rotulo: str, configuracao: str, agente, mensagem: str, linhas: list[str]) -> None:
    try:
        result = await Runner.run(agente, mensagem)
    except Exception as exc:
        erro = f"{type(exc).__name__}: {exc}"
        print(f"\n===== {rotulo} | {configuracao} =====")
        print(f"Cliente: {mensagem}")
        print(f"Erro na execução: {erro}")
        linhas.extend(
            [
                f"===== {rotulo} | {configuracao} =====",
                f"Agente: {agente.name}",
                f"tool_use_behavior: {agente.tool_use_behavior}",
                f"tool_choice: {agente.model_settings.tool_choice}",
                f"Cliente: {mensagem}",
                f"Erro na execução: {erro}",
                "",
            ]
        )
        return

    chamadas, retornos = _ferramentas_chamadas(result)
    final_output = str(result.final_output)
    saida_da_ferramenta = final_output in retornos

    print(f"\n===== {rotulo} | {configuracao} =====")
    print(f"Cliente: {mensagem}")
    print(f"Ferramentas chamadas: {', '.join(chamadas) if chamadas else 'nenhuma'}")
    print(f"Respostas do modelo nesta execução: {len(result.raw_responses)}")
    print(f"final_output veio direto da ferramenta: {'sim' if saida_da_ferramenta else 'não'}")
    print(f"final_output:\n{final_output}")

    linhas.extend(
        [
            f"===== {rotulo} | {configuracao} =====",
            f"Agente: {agente.name}",
            f"tool_use_behavior: {agente.tool_use_behavior}",
            f"tool_choice: {agente.model_settings.tool_choice}",
            f"Cliente: {mensagem}",
            f"Ferramentas chamadas: {', '.join(chamadas) if chamadas else 'nenhuma'}",
        ]
    )

    for retorno in retornos:
        linhas.append(f"Retorno da ferramenta: {retorno}")

    linhas.extend(
        [
            f"Respostas do modelo nesta execução: {len(result.raw_responses)}",
            f"final_output veio direto da ferramenta: {'sim' if saida_da_ferramenta else 'não'}",
            "final_output:",
            final_output,
            "",
        ]
    )


async def main(prediction_id: str) -> None:
    linhas = [
        "DEMONSTRAÇÃO - tool_use_behavior E tool_choice",
        "Cada execução começa sem histórico, para que uma não influencie a outra.",
        "",
    ]

    await executar("A1", "padrão (run_llm_again)", support_agent, MENSAGEM_A, linhas)
    await executar("A2", "stop_on_first_tool", support_agent_stop_on_first_tool, MENSAGEM_A, linhas)
    await executar("B1", "sem tool_choice", support_agent, mensagem_b(prediction_id), linhas)
    await executar("B2", "tool_choice=buscar_predicao", support_agent_tool_choice, mensagem_b(prediction_id), linhas)

    TRANSCRIPT_PATH.write_text("\n".join(linhas), encoding="utf-8")
    print(f"\nTranscrição salva em: {TRANSCRIPT_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Compara o agente com e sem stop_on_first_tool e com e sem tool_choice."
    )
    parser.add_argument("--prediction-id", type=str, required=True)
    args = parser.parse_args()

    try:
        uuid.UUID(args.prediction_id)
    except ValueError:
        parser.error("--prediction-id precisa ser um UUID válido.")

    asyncio.run(main(args.prediction_id))