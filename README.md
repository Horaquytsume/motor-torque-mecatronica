# motor-torque-mecatronica

[![Autoteste](https://github.com/Horaquytsume/motor-torque-mecatronica/actions/workflows/autoteste.yml/badge.svg)](https://github.com/Horaquytsume/motor-torque-mecatronica/actions/workflows/autoteste.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)

**Projeto: motor torque Mecatrônica**

Simulador educativo de motores desenvolvido para o projeto de Mecatrônica. O programa
compara cinco tipos de motor — **hidrogênio, gasolina, etanol, diesel e elétrico** —
mostrando torque, potência, força nas rodas, marcha, consumo e distância percorrida em
um percurso simulado, com uma interface gráfica em Kivy.

> ⚠️ Os modelos são aproximados e didáticos: os valores de torque, potência, consumo,
> marchas e força **não representam veículos reais**.

## Sumário

- [Recursos](#recursos)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como executar](#como-executar)
- [Autoteste](#autoteste)
- [Integração contínua (CI)](#integração-contínua-ci)
- [Licença](#licença)

## Recursos

- Comparação de cinco tipos de motor em um mesmo percurso simulado.
- Cálculo de torque, potência, força nas rodas, rotação (RPM), marcha e consumo.
- Visualização 3D esquemática do motor a combustão (pistão, cilindros, virabrequim).
- Controles interativos: acelerador, freio, carga, rotação visual e troca de motor.
- Simulação de falha e reparo do motor a hidrogênio.
- Autoteste automatizado (`--teste`) executado na CI em Python 3.10, 3.11 e 3.12.

## Estrutura do repositório

```
motor-torque-mecatronica/
├── simulador.py                 # Simulador (interface gráfica em Kivy)
├── requirements.txt             # Dependências do projeto
├── README.md                    # Este arquivo
├── LICENSE                      # Licença MIT
├── .gitignore                   # Regras de ignore (Python, Kivy, Buildozer)
└── .github/
    └── workflows/
        └── autoteste.yml        # Pipeline de CI (autoteste + interface + screenshot)
```

## Requisitos

- Python 3.10 ou superior (testado em 3.10, 3.11 e 3.12)
- Kivy

## Instalação

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Como executar

Abrir a interface gráfica:

```bash
python simulador.py
```

## Autoteste

Rodar apenas o autoteste, sem abrir a interface:

```bash
python simulador.py --teste
```

O autoteste valida motores, aceleração, frenagem, consumo, falha e reparo.

## Integração contínua (CI)

O workflow [`.github/workflows/autoteste.yml`](.github/workflows/autoteste.yml) roda a cada
`push` e `pull_request` na branch `main` (e manualmente via `workflow_dispatch`):

1. **Autoteste** — verifica a sintaxe e executa `--teste` em Python 3.10, 3.11 e 3.12.
2. **Interface Kivy** — instala Kivy e valida os imports da interface sob Xvfb.
3. **build() sob Xvfb** — instancia o `Simulador` e executa `build()`.
4. **Screenshot sob Xvfb** — roda o app com `run()` e publica um screenshot como artefato.

## Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE) para mais detalhes.

Copyright (c) 2026 Walace Baieta
