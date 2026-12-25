# Query algorithm toolkit

Deutsch-Jozsa, Bernstein-Vazirani and Simon's algorithm in Qiskit, run on a local simulator. It follows Lessons 5 and 6 of John Watrous's *Understanding Quantum Information and Computation*.

## The query model

We are given a function $f:\{0,1\}^n\to\{0,1\}^m$ as a black box and want to learn something about it. The cost of an algorithm is the number of times it uses the box.

A quantum computer gets the box as a unitary gate:

$$U_f\lvert x\rangle\lvert y\rangle=\lvert x\rangle\lvert y\oplus f(x)\rangle$$

Keeping $x$ and XORing $f(x)$ into $y$ makes the gate reversible even when $f$ is not. Applying it twice gives back the input.

`oracle.py` builds $U_f$ from a truth table. For $f(x)=x$, with basis states numbered $x+2y$:

$$U_f=\begin{pmatrix}1&0&0&0\\0&0&0&1\\0&0&1&0\\0&1&0&0\end{pmatrix}$$

The algorithms receive only the gate. The truth tables exist so that the tests know the right answer.

## The problems

| Problem | Promise about $f$ | Find | Classical queries | Quantum queries |
|---|---|---|---|---|
| Deutsch-Jozsa | $m=1$, constant or balanced | which of the two | $2^{n-1}+1$ to be certain | 1 |
| Bernstein-Vazirani | $f(x)=s\cdot x \bmod 2$ | $s$ | $n$ | 1 |
| Simon | $f(x)=f(y)$ exactly when $y\in\{x,\,x\oplus s\}$ | $s$ | about $2^{n/2}$ | about $n$ |

Balanced means $f$ is 0 on half of the inputs and 1 on the other half. Deutsch's problem is the case $n=1$.

The Deutsch-Jozsa advantage is over classical algorithms that must never be wrong. A randomized classical algorithm that accepts a small chance of error needs only a few queries. Simon's problem is hard classically even with randomness.

## How the algorithms work

All three put $x$ into a superposition of every input, query once per run, and apply Hadamard gates so that the amplitudes interfere. The identity behind the last step is

$$H^{\otimes n}\lvert x\rangle=\frac{1}{\sqrt{2^n}}\sum_{z}(-1)^{x\cdot z}\lvert z\rangle$$

### Phase kickback

If $y$ starts in $\lvert-\rangle$, flipping it only changes the sign, so

$$U_f\lvert x\rangle\lvert-\rangle=(-1)^{f(x)}\lvert x\rangle\lvert-\rangle$$

The value of $f(x)$ moves from the output qubit to the sign in front of $\lvert x\rangle$.

### Deutsch-Jozsa

Circuit: set $y$ to $\lvert-\rangle$, apply H to $x$, query, apply H to $x$, measure $x$. The state of $x$ before measuring is

$$\sum_{z}\left(\frac{1}{2^n}\sum_{x}(-1)^{f(x)+x\cdot z}\right)\lvert z\rangle$$

The amplitude of $z=0^n$ is the average of $(-1)^{f(x)}$. It is $\pm1$ when $f$ is constant and 0 when $f$ is balanced. So all zeros means constant and anything else means balanced.

### Bernstein-Vazirani

The circuit is the same. After the query, $x$ is in the state $H^{\otimes n}\lvert s\rangle$, because the sign on each $\lvert x\rangle$ is $(-1)^{s\cdot x}$. The second layer of H undoes this and the measurement gives $s$.

### Simon

Here $y$ starts in $\lvert0\rangle$. Each output of $f$ is shared by $x$ and $x\oplus s$, and after the final H their amplitudes add:

$$(-1)^{x\cdot z}+(-1)^{(x\oplus s)\cdot z}=(-1)^{x\cdot z}\big(1+(-1)^{s\cdot z}\big)$$

This is zero when $s\cdot z=1$, so every measured $z$ satisfies $s\cdot z=0 \pmod 2$. One run does not identify $s$. `simon.py` runs $n+20$ times and crosses out each nonzero candidate that disagrees with some $z$. A candidate that survives is $s$. If none survives, $s=0^n$. The chance of a wrong answer is below one in a million.

Crossing out candidates takes classical time that grows as $2^n$. Gaussian elimination would solve the same equations much faster, with the same number of queries.

## Building an oracle from gates

A truth table needs every value of $f$ in advance and the matrix doubles in size with each extra bit. `uncompute.py` builds small oracles from CNOT and Toffoli gates with a scratch qubit $a$:

1. Compute a partial result into $a$.
2. Use $a$ to change $y$.
3. Uncompute, by running step 1 in reverse, so that $a$ returns to 0.

Without step 3, $a$ keeps a record of $x$. Amplitudes only cancel when they belong to the same basis state of all the qubits, so two terms with different values of $a$ can no longer cancel. With $s=101$, Bernstein-Vazirani then returns `101` or `000` at random. The Simon example happens to still work, because its leftover value equals $f(x)$, which $y$ already holds.

## Running it

You need [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest -q
```

Each of these files also runs as a demo:

```bash
uv run python oracle.py
uv run python deutsch_jozsa.py
uv run python bernstein_vazirani.py
uv run python simon.py
uv run python uncompute.py
```

## Layout

```
oracle.py               truth table to U_f
deutsch_jozsa.py        Deutsch-Jozsa, and the circuit shared with Bernstein-Vazirani
bernstein_vazirani.py
simon.py
uncompute.py            oracles built from gates
tests/                  test_oracle.py, test_algorithms.py, test_uncompute.py
```

## Conventions and limits

- Qiskit is little-endian: qubit 0 is the rightmost bit. The $x$ register uses the lowest qubits, then $y$, then any scratch qubit. Watrous's slides draw states in the same order.
- Everything runs on a noiseless simulator.
- The oracles are dense matrices, so only small $n$ is practical.