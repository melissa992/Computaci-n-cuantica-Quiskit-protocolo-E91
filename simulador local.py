# Importaciones necesarias en Qiskit
from qiskit import QuantumCircuit
from qiskit_aer import Aer
import matplotlib.pyplot as plt
import numpy as np
import random

# Uso del simulador local
aer_backend = Aer.get_backend('qasm_simulator')

# Definición de bases de medición para Alice y Bob
alice_angles = [0.0, np.pi / 4, np.pi / 2]          # 0°, 45°, 90°
bob_angles = [np.pi / 4, np.pi / 2, 3 * np.pi / 4]  # 45°, 90°, 135°


def prepare_singlet(circuit: QuantumCircuit) -> None:
    """Prepara el estado singlete |ψ-> = (|01> - |10>)/√2."""
    circuit.x(1)
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.z(0)


def measure_in_basis(circuit: QuantumCircuit, qubit: int, cbit: int, angle: float) -> None:
    """Mide un qubit en una base arbitraria definida por un ángulo en el plano X-Z."""
    circuit.ry(-angle, qubit)
    circuit.measure(qubit, cbit)


def run_e91(num_runs: int = 200):
    """Ejecuta el protocolo E91 con mediciones en bases aleatorias."""
    alice_bases = []
    bob_bases = []
    alice_results = []
    bob_results = []

    for _ in range(num_runs):
        a = random.randrange(3)
        b = random.randrange(3)
        qc = QuantumCircuit(2, 2)
        prepare_singlet(qc)
        measure_in_basis(qc, 0, 0, alice_angles[a])
        measure_in_basis(qc, 1, 1, bob_angles[b])

        result = aer_backend.run(qc, shots=1).result()
        counts = result.get_counts()
        shot = next(iter(counts))

        # En Qiskit, la cadena de salida es c1c0 si se usaron dos bits clásicos.
        alice_bit = int(shot[1])
        bob_bit = int(shot[0])

        alice_bases.append(a)
        bob_bases.append(b)
        alice_results.append(alice_bit)
        bob_results.append(bob_bit)

    return alice_bases, bob_bases, alice_results, bob_results


def sift_key(alice_bases, bob_bases, alice_results, bob_results):
    """Extrae la clave de los eventos donde Alice y Bob eligieron la misma base."""
    alice_key = []
    bob_key = []
    test_samples = []

    for a, b, ai, bi in zip(alice_bases, bob_bases, alice_results, bob_results):
        if a == b:
            alice_key.append(ai)
            bob_key.append(1 - bi)  # En el singlete, los resultados son anticolaborados
        else:
            test_samples.append((a, b, ai, bi))

    return alice_key, bob_key, test_samples


def calculate_error_rate(alice_key, bob_key):
    """Calcula la tasa de errores entre la clave de Alice y la clave corregida de Bob."""
    if not alice_key:
        return 0.0
    errors = sum(1 for ak, bk in zip(alice_key, bob_key) if ak != bk)
    return errors / len(alice_key)


def plot_results(alice_bases, bob_bases, alice_key, bob_key, test_samples):
    """Genera gráficos de la clave, uso de bases y coincidencias de seguridad."""
    # Histograma de bits en la clave
    alice_counts = [alice_key.count(0), alice_key.count(1)]
    bob_counts = [bob_key.count(0), bob_key.count(1)]

    fig, axs = plt.subplots(1, 3, figsize=(16, 5))

    axs[0].bar([0, 1], alice_counts, width=0.35, label='Alice', alpha=0.7)
    axs[0].bar([0.35, 1.35], bob_counts, width=0.35, label='Bob', alpha=0.7)
    axs[0].set_title('Distribución de bits en la clave')
    axs[0].set_xlabel('Bit')
    axs[0].set_ylabel('Frecuencia')
    axs[0].set_xticks([0, 1])
    axs[0].legend()

    # Uso de bases
    alice_usage = [alice_bases.count(i) for i in range(3)]
    bob_usage = [bob_bases.count(i) for i in range(3)]
    indices = np.arange(3)
    axs[1].bar(indices - 0.15, alice_usage, width=0.3, label='Alice')
    axs[1].bar(indices + 0.15, bob_usage, width=0.3, label='Bob')
    axs[1].set_title('Uso de bases de medición')
    axs[1].set_xlabel('Índice de base')
    axs[1].set_ylabel('Veces elegido')
    axs[1].set_xticks(indices)
    axs[1].set_xticklabels(['0', '1', '2'])
    axs[1].legend()

    # Coincidencias en muestras de seguridad
    same_count = sum(1 for a, b, ai, bi in test_samples if ai == bi)
    diff_count = len(test_samples) - same_count
    axs[2].bar(['Coinciden', 'No coinciden'], [same_count, diff_count], color=['tab:blue', 'tab:orange'])
    axs[2].set_title('Muestras de seguridad')
    axs[2].set_ylabel('Cantidad de pares')

    fig.tight_layout()
    plt.savefig('e91_results.png')
    print('- Gráfico guardado en e91_results.png')


def main():
    num_runs = 300
    alice_bases, bob_bases, alice_results, bob_results = run_e91(num_runs)
    alice_key, bob_key, test_samples = sift_key(alice_bases, bob_bases, alice_results, bob_results)
    error_rate = calculate_error_rate(alice_key, bob_key)

    print('Protocolo E91 completado:')
    print(f'- Tareas totales: {num_runs}')
    print(f'- Resultado clave (mismas bases): {len(alice_key)} bits')
    print(f'- Error entre Alice y Bob: {error_rate * 100:.2f}%')
    print(f'- Muestras para prueba de seguridad (bases diferentes): {len(test_samples)}')

    if alice_key == bob_key:
        print('- Las claves de Alice y Bob coinciden después de corregir la anticolaboración.')
    else:
        print('- Hay discrepancias en la clave tras la corrección. Revise el protocolo.')

    if test_samples:
        same_count = sum(1 for a, b, ai, bi in test_samples if ai == bi)
        print(f'- En las muestras de seguridad, hay {same_count} coincidencias de bits entre Alice y Bob.')

    plot_results(alice_bases, bob_bases, alice_key, bob_key, test_samples)


if __name__ == '__main__':
    main()
