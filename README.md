# motor-torque-mecatronica

[![Autoteste](https://github.com/Horaquytsume/motor-torque-mecatronica/actions/workflows/autoteste.yml/badge.svg)](https://github.com/Horaquytsume/motor-torque-mecatronica/actions/workflows/autoteste.yml)

**Projeto: motor torque Mecatrônica**

Simulador educativo de motores desenvolvido para o projeto de Mecatrônica. O programa compara cinco tipos de motor — hidrogênio, gasolina, etanol, diesel e elétrico — mostrando torque, potência, força nas rodas, marcha, consumo e distância percorrida em um percurso simulado.

## Arquivo

- `ci_1391bcd064203a3f.py` — simulador (interface gráfica em Kivy).

## Requisitos

- Python 3.8 ou superior
- Kivy

```bash
python -m pip install kivy
```

## Como executar

```bash
python ci_1391bcd064203a3f.py
```

Para rodar apenas o autoteste (sem abrir a interface):

```bash
python ci_1391bcd064203a3f.py --teste
```

## Aviso

Os modelos são aproximados e didáticos: os valores de torque, potência, consumo, marchas e força não representam veículos reais.
