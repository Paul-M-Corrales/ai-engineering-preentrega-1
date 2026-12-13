import asyncio
import traceback
from contextlib import aclosing
from pydantic import ValidationError

from schemas.llm_request import LLMRequest
from services.llm_manager import AsyncLLMManager

import config


async def main():

    print("=" * 50)
    print("AI ENGINEERING - PREENTREGA 1")
    print("Cliente de LLM robusto y asincrono")
    print("=" * 50)

    manager = None

    try:
        manager = AsyncLLMManager()

        print(f"Proveedor: {config.LLM_PROVIDER}")

        while True:

            print("\n1. Generar respuesta completa")
            print("2. Generar respuesta con streaming")
            print("3. Salir")

            option = input("\nSelecciona una opcion: ").strip()

            if option == "3":
                print("Programa finalizado.")
                break

            if option not in ("1", "2"):
                print("Opcion invalida.")
                continue

            prompt = input("\nIngresa tu prompt: ")

            try:
                request = LLMRequest(prompt=prompt)

                if option == "1":
                    response = await manager.generate(request)
                    print(f"\nRespuesta:\n{response}")

                elif option == "2":
                    print("\nRespuesta en tiempo real:\n")

                    async with aclosing(
                        manager.stream(request)
                    ) as stream:

                        async for chunk in stream:
                            print(chunk, end="", flush=True)

                    print()

            except ValidationError:
                print("\nError: parametros de entrada invalidos.")

            except TimeoutError:
                print("\nError: tiempo de espera agotado.")

            except Exception as error:
                print(f"\nError del proveedor: {type(error).__name__}")
                traceback.print_exc()

    except Exception as error:
        print(f"Error de configuracion: {type(error).__name__}")
        traceback.print_exc()

    finally:
        if manager is not None:
            await manager.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")