<img src="assets/banner.jpg" width="100%" alt="Banner: an accelerator floorplan and timing waveforms, with a grumpy black duck in orange glasses reading a UVM log that ends in 'UVM_FATAL [DUCK] Fix RTL.'">

# Rawan Mansour Abdelrahman Abdelkader

Hi, I'm Rawan, a final-year Electronics and Communications Engineering student at E-JUST (Egypt-Japan University of Science and Technology).

I enjoy building hardware projects and working through the technical details: architecting the datapath, choosing the number formats, pipelining the design to meet timing, and making sure it sustains the throughput it was built for. I work mostly in SystemVerilog on FPGAs, from RTL through synthesis to verification.

What I like about hardware is that the same engineering questions come up in every field. How is the data represented, and how many bits does each stage need? How many operations per clock are required, and how many multipliers or DSP slices can the design afford? Where do the pipeline registers go so the design meets timing? How does data move in and out without stalling, and what happens when the next block applies backpressure?

The answers change from one domain to another:

- **Signal processing:** fixed-point formats, word growth, rounding and saturation, and sharing multipliers between real and complex arithmetic while still processing one sample per clock.
- **Communications:** streaming at line rate within a fixed latency budget, for example correlating incoming samples against a known preamble as they arrive.
- **Control and optimization:** an iterative solver has to return its answer before the next control step, so the latency must be bounded and repeatable, not just low on average.
- **AI:** dataflow choices in a systolic array, how weights and activations are reused, how large the on-chip buffers need to be, and how to overlap memory transfers with compute so the multipliers are not left waiting.

The list does not stop there. Image and video processing, robotics, cryptography and scientific computing reach the same point: an algorithm that works in software now has to meet a rate, a latency or a power limit in hardware. I'm interested in all of these, and I'm happy to learn a new domain when a hardware problem leads there.

<img src="assets/duck-scene.svg" width="100%" alt="Animated scene: the grumpy duck walks across five stations (DSP, Comms, Control, AI, Embedded) and stops at each one to take notes: word growth?, line rate?, worst-case latency?, DSP utilization?, power budget?. Under each station a hardware block lights up its SystemVerilog, FPGA and UVM tiles while data packets move between the stations and the hardware.">

Building the design is half of the work. The other half is showing that it is correct. For that I write UVM testbenches with reference models, scoreboards, assertions and functional coverage, and I aim to close coverage rather than stop at "no errors". I'm also exploring how language models can help with parts of this work, such as turning a specification into assertions.

The duck in the banner is my design reviewer, and it is hard to please. A few of its usual comments:

<img src="assets/duck-log.svg" width="100%" alt="The grumpy duck reviewing my work. Its comments type out one by one: 0 mismatches? Run another seed. / 99.96% coverage is not 100%. / Timing met. With how much slack? / Fix RTL.">

I graduate in January 2027. If you work on digital hardware in any field, I'd be glad to connect.

<img src="assets/wave.svg" width="100%" alt="">

<p align="center"><a href="https://www.linkedin.com/in/rawan-abdelkader-28a8092b2">LinkedIn</a> · <a href="mailto:rawan.abdelkader2722@gmail.com">Email</a></p>
