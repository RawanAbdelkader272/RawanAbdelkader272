<h1 align="center">Rawan Mansour Abdelrahman Abdelkader</h1>

<img src="assets/banner.jpg" width="100%" alt="Banner with an accelerator floorplan and timing waveforms, and a grumpy black duck in orange glasses reading a UVM log that ends in UVM_FATAL [DUCK] Fix RTL.">

Hi, I'm Rawan, a final-year Electronics and Communications Engineering student at E-JUST (Egypt-Japan University of Science and Technology).

I turn algorithms into digital hardware. The RTL has to meet timing, keep up with its data rate, and be verified before anyone depends on it. I work mainly in SystemVerilog, with UVM for verification.

This duck is my design reviewer. It is hard to please, and it rarely signs off on the first try.

<img src="assets/duck-scene.svg" width="100%" alt="Animated scene. The grumpy duck walks across five stations, DSP, Comms, Control, ML and SoC, takes notes at each one and pins a red flag on it. Under each station a hardware block lights up three parts that domain needs, such as MAC, FIR and FFT for DSP or PE, SRAM and DMA for ML, while data packets move between the stations and the hardware.">

In the scene above, the duck visits five domains and flags every one of them. Each domain asks something different of the hardware.

In signal processing, the hardware has to take a new sample every clock. I choose the number formats, track how the word length grows, and decide where to round and saturate. In communications, data arrives at line rate with a fixed latency budget, so the datapath has to stream without waiting. For a controller, a late answer is a wrong answer, so the worst-case latency matters more than the average. In an SoC, custom logic also shares one bus, one register map and one power budget with a CPU.

Still, these domains often run into the same problem. When an algorithm runs too slowly or uses too much power on a processor, I build hardware that does the same work faster and with less energy. That is hardware acceleration, and it ties these domains together. I'm happy to learn a new domain when a hardware problem leads there.

Most of the speedup comes from finding the part that limits performance and giving it a parallel, pipelined datapath. Keeping that datapath busy depends on the memory side, so I plan the on-chip buffers and the DMA transfers as carefully as the compute. The accelerator also needs a clean register interface so software on the CPU can drive it. I verify every design against a reference model and compare its throughput, latency and energy with a CPU or GPU baseline.

Much of my work is on hardware accelerators for ML models. I also use ML in my own flow, mainly LLM-based tools that speed up design and verification.

Every design still has to get past the duck.

<img src="assets/duck-log.svg" width="100%" alt="The grumpy duck holds up a hand while it reviews my work, and its comments type out one by one. Run it again. Not yet. Fix RTL.">

I graduate in January 2027. If you work on digital hardware in any field, I'd be glad to connect.

<img src="assets/wave.svg" width="100%" alt="">

<p align="center"><a href="https://www.linkedin.com/in/rawan-abdelkader-28a8092b2">LinkedIn</a> · <a href="mailto:rawan.abdelkader2722@gmail.com">Email</a></p>
