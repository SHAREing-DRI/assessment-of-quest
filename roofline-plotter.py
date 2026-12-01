import numpy as np
import matplotlib.pyplot as plt

def main():
    """
    Roofline plotter program relying on
        * hw_bw:   Hardware bandwidth
        * hw_peak: Hardware peak FLOPS
        * sw_peak: Application peak FLOPS
        * sw_op:   Application operational intensity
    """

    # hardware data
    hw_bw = 220478.17
    hw_peak = 242497.58

    # software/application data
    sw_peak = 26111.5713
    sw_op = 0.3328

    # plotting data
    x = np.linspace(0, 10*sw_op, 10000)
    roof = np.array([i*hw_bw if i*hw_bw < hw_peak else hw_peak for i in x])

    # plotting routines
    fig, ax = plt.subplots()
    ax.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    ax.grid(True)

    ax.plot(x, roof, 'k', linewidth=4.0)
    ax.plot(sw_op, sw_peak, 'ro')

    ax.set_xlabel('Operational Intensity [MFLOPS/MBytes]')
    ax.set_ylabel('Performance [MFLOPS]')
    ax.set_title('QuEST (MPI+OpenMP) 29 Qubits')

    ax.set_xlim(0, x.max())
    ax.set_ylim(0, 1.05*hw_peak)

    plt.savefig('./roofline-quest.png')

if __name__ == "__main__":
    main()
