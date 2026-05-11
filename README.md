# Simulador del Protocolo E91

Este proyecto simula el protocolo E91 de distribución cuántica de clave (QKD) usando Qiskit.

## Requisitos
- Python 3.x
- Qiskit: `pip install qiskit`
- Qiskit Aer: `pip install qiskit-aer`
- Matplotlib: `pip install matplotlib`
- NumPy: `pip install numpy`

## Uso
Ejecuta el script:
```bash
python "simulador local.py"
```

Esto generará resultados en consola y un gráfico en `e91_results.png`.

## Descripción
- Prepara pares de qubits entrelazados.
- Alice y Bob miden en bases aleatorias.
- Extrae clave de rondas con bases idénticas.
- Calcula errores y genera gráficos.

## Resultados
- Clave generada con tasa de error.
- Gráficos de distribución de bits, uso de bases y coincidencias de seguridad.