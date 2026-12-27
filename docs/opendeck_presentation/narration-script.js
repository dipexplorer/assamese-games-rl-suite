/* Spoken-only narration script matching korikhel_deck.html (8 slides). */
window.__NARRATION = {
  voiceId: "",
  modelId: "eleven_multilingual_v2",
  gapSeconds: 0.5,

  slides: [
    // Slide 1: Title
    {
      lines: [
        "Good morning everyone. We present our B.Tech seventh semester project: a Gymnasium reinforcement learning environment and associated experimentation for Kori Khel, a traditional Assamese board game, developed at Gauhati University under the guidance of Rupam Bhattacharyya."
      ]
    },
    // Slide 2: Motivation (3 steps)
    {
      lines: [
        "Why study Kori Khel in reinforcement learning?",
        "First, standard benchmarks center on Western games, leaving Assamese oral-tradition games unrepresented.",
        "Second, turning unwritten rules into an executable open-source Python engine preserves cultural heritage.",
        "Third, six cowrie shells create a nine point three eight percent entry bottleneck that stresses unmasked policy gradients."
      ]
    },
    // Slide 3: Game Rules (1 step)
    {
      lines: [
        "Instead of a six-sided die, Kori Khel uses six cowrie shells following a binomial six zero point five distribution. Mudra, Jagowa, and Pochi grant bonus turns.",
        "Tokens start at Base zero and can only enter on Jagowa, a ten-step roll with just nine point three eight percent probability. Landing on a lone opponent outside the eight safe zones sends it back to Base."
      ]
    },
    // Slide 4: MDP & Environment (3 steps)
    {
      lines: [
        "We compress the physical cross-shaped board into a seventy-three state one-D track per player.",
        "First, global collisions on the shared sixty-four cell ring map deterministically using a modulo sixteen player offset.",
        "Second, KoriKhelEnv exposes a thirty-dimensional integer observation vector paired with four discrete token actions and dynamic action masks.",
        "Third, shaped rewards balance progress, captures, safe landings, and final match wins."
      ]
    },
    // Slide 5: Action Masking vs Standard PPO (2 steps)
    {
      lines: [
        "Next, we compare penalty-based P.P.O. against invalid-action masking over two million training timesteps.",
        "Unmasked Standard P.P.O. receives a minus two penalty on illegal moves, yet still proposes invalid actions in eleven point eight three percent of decisions.",
        "Maskable P.P.O. sets illegal logits to minus infinity before softmax, guaranteeing one hundred percent rule adherence."
      ]
    },
    // Slide 6: Training Dynamics (3 steps)
    {
      lines: [
        "Here are the fifty-episode moving averages across two million training timesteps.",
        "Maskable P.P.O. keeps mean episode reward steady between one hundred six point eight and one hundred nine point five.",
        "Its episode horizon holds flat near fifty-nine decisions, avoiding the two-hundred step penalty spikes seen in Standard P.P.O.",
        "In multi-token choice states, the top action averages probability zero point five nine one."
      ]
    },
    // Slide 7: Empirical Validation (1 step)
    {
      lines: [
        "Across thirty independent one-thousand game runs, Maskable P.P.O. achieves a thirty-six point five three percent win rate with one hundred percent rule adherence, beating both Standard P.P.O. and the heuristic opponents.",
        "A uniform random-legal baseline scores thirty-seven point five nine percent, showing that greedy furthest-token opponents leave solo tokens exposed and motivating self-play next semester."
      ]
    },
    // Slide 8: Visualizer & Roadmap (2 steps)
    {
      lines: [
        "Finally, we built an interactive nineteen-by-nineteen Flask web board to inspect cowrie throws and agent moves step-by-step.",
        "In semester seven we delivered a decoupled simulator, verified action masking, and baseline benchmarks.",
        "In semester eight we plan to add three to four more Assamese games, extend the web visualizers, integrate the three-blow rule into the engine, and run controlled self-play ablations."
      ]
    }
  ]
};
