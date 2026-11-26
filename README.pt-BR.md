# RT3S-SSTV

[English](README.md) | **Português (BR)**

Um aplicativo pequeno para Windows que baixa as imagens SSTV guardadas dentro de um Retevis RT3S com o
firmware SP7TEAM EMCOM e salva como arquivos PNG. Sem linha de comando.

> **Esta é apenas uma ferramenta de conveniência.** É uma interface gráfica simples sobre os scripts que
> já existem no projeto original, [sptq/opengd77-rt3s-experiments](https://github.com/sptq/opengd77-rt3s-experiments)
> (SP7TQ, um fork do [OpenGD77](https://www.opengd77.com)). Todo o protocolo do rádio e a decodificação
> das imagens são trabalho deles. Este repositório não tem vínculo com esse projeto nem com o OpenGD77.
> A ferramenta original é `MDUV380_firmware/tools/opengd77_sstv.py`.

## O que faz

O firmware salva toda imagem SSTV de 30 linhas ou mais na flash SPI do rádio e mantém as **8 mais
recentes**. O app lê essa área pela porta serial USB do rádio, converte as imagens para PNG (ampliadas
3x) e mostra miniaturas com horário UTC, modo e frequência.

- Lista as portas seriais, com o modo "Automático" que escolhe o rádio quando só uma porta parece ser ele.
- Mostra a pasta de destino antes de baixar (padrão `Imagens\RT3S-SSTV`) e permite mudar. A escolha fica salva.
- Imagens com o mesmo horário e modo se sobrescrevem. O rádio guarda só 8, então baixe com frequência.
- Salva o dump bruto (`.bin`) ou abre um já salvo, sem rádio.
- Somente leitura: o app nunca grava no rádio.

## Capturas de tela

![Janela principal](docs/screenshot-main.png)

![Imagens baixadas](docs/screenshot-pictures.png)

## Uso

1. Ligue o rádio em **modo normal** (não DFU), conecte o cabo USB e feche o CPS e qualquer aba do navegador que use o rádio.
2. Abra o `RT3S-SSTV.exe` (veja Releases) ou rode `python RT3S_SSTV.pyw`.
3. Clique em **Baixar imagens do radio**.

Precisa do firmware do SP7TQ com o armazenamento SSTV. O OpenGD77 original não tem isso.

## Rodar do código / compilar

```powershell
pip install -r requirements.txt
python RT3S_SSTV.pyw
# exe em arquivo único:
pip install pyinstaller
.\build.ps1
```

O `.exe` não é assinado e o Windows SmartScreen pode avisar ("Mais informações" > "Executar assim mesmo").
Alguns antivírus marcam executáveis do PyInstaller como falso positivo. Se preferir, compile você mesmo.

## Arquivos

| Arquivo | Origem |
|---|---|
| `RT3S_SSTV.pyw` | A interface (este repositório) |
| `opengd77_sstv.py`, `opengd77_screenshot.py`, `opengd77_custom_data.py` | Copiados sem alteração de [sptq/opengd77-rt3s-experiments](https://github.com/sptq/opengd77-rt3s-experiments/tree/main/MDUV380_firmware/tools) |

## Licença

Somente uso não comercial. Os arquivos copiados do projeto original estão sob a licença BSD-3-Clause
modificada do OpenGD77, que proíbe uso comercial (cláusula 4), e essa restrição vale para todo este
repositório. Veja [LICENSE](LICENSE).

Use por sua conta e risco. Não é uma ferramenta oficial.
