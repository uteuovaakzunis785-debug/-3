# -*- coding: utf-8 -*-
"""English version of the script (same structure as script.py)."""

SECTIONS = {
    "intro": "Introduction",
    "history": "Part 1 · History",
    "what": "Part 2 · What is a rocket?",
    "how": "Part 3 · How does it work?",
    "launch": "Part 4 · Launch",
    "space": "Part 5 · In space",
    "facts": "Part 6 · 5 fun facts",
    "outro": "Conclusion",
}


def L(scene, text, tts=None, **kw):
    d = {"scene": scene, "text": text, "tts": tts or text}
    d.update(kw)
    return d


def H(section, num, title, tts):
    return {"scene": "heading", "section": section, "num": num,
            "title": title, "text": "", "tts": tts}


LINES = [
    {"scene": "title", "section": "intro", "text": "",
     "tts": "How did rockets appear, and how do they fly into space?"},

    # ---------- INTRO ----------
    L("intro", "Do you know how rockets first appeared?", section="intro"),
    L("intro", "Today, rockets carry people, satellites and all kinds of research probes into space.", section="intro"),
    L("intro", "But did you know that their story began more than a thousand years ago?", section="intro"),
    L("intro", "Long ago, people could only launch simple fireworks.", section="intro", fireworks=True),
    L("intro", "And now, giant rockets leave the Earth and help us explore other planets!", section="intro", planets=True),
    L("intro", "How did this happen?", section="intro"),
    L("intro", "Today, we will explore together how rockets were invented, how they work, and how they fly into space!", section="intro"),

    # ---------- 1. HISTORY ----------
    H("history", 1, "The history of rockets", "Part one. The history of rockets."),
    L("history", "The history of rockets began in China, around the 9th century.",
      "The history of rockets began in China, around the ninth century.", section="history", ev=0),
    L("history", "At that time, the Chinese used gunpowder to build the first simple rockets.", section="history", ev=0),
    L("history", "They were mostly used for festive fireworks and for military purposes.", section="history", ev=0),
    L("history", "In the 13th century, rockets began to spread to other countries.",
      "In the thirteenth century, rockets began to spread to other countries.", section="history", ev=1),
    L("history", "But those rockets looked nothing like the space rockets we have today.", section="history", ev=1),
    L("history", "The idea of real space rockets came much later.", section="history", ev=1),
    L("history", "In 1903, Russian scientist Konstantin Tsiolkovsky explained scientifically how a rocket could fly into space.",
      "In nineteen oh three, Russian scientist Konstantin Tsiolkovsky explained scientifically how a rocket could fly into space.",
      section="history", ev=2),
    L("history", "He developed the idea of multi-stage rockets.", section="history", ev=2),
    L("history", "In 1926, American scientist Robert Goddard successfully launched the first liquid-fuel rocket.",
      "In nineteen twenty-six, American scientist Robert Goddard successfully launched the first liquid-fuel rocket.",
      section="history", ev=3),
    L("history", "This was a huge step in the development of rocket technology.", section="history", ev=3),
    L("history", "And in 1957, the first artificial satellite in human history — Sputnik 1 — was launched into space.",
      "And in nineteen fifty-seven, the first artificial satellite in human history, Sputnik One, was launched into space.",
      section="history", ev=4),
    L("history", "After that, space exploration reached a whole new level!", section="history", ev=4),

    # ---------- 2. WHAT IS A ROCKET ----------
    H("what", 2, "What is a rocket?", "Part two. What is a rocket?"),
    L("what", "A rocket is a special flying vehicle designed to travel into space.", section="what", step=0),
    L("what", "Unlike airplanes, a rocket does not need wings to fly.", section="what", step=1),
    L("what", "It moves with the help of powerful engines.", section="what", step=2),
    L("what", "Extremely hot gases shoot out of the engine downward at very high speed.", section="what", step=3),
    L("what", "At the same time, the rocket moves in the opposite direction — upward.", section="what", step=4),
    L("what", "This is explained by Newton's third law of motion.", section="what", step=5),
    L("what", "Its meaning is simple: for every action, there is an equal and opposite reaction.", section="what", step=6),
    L("what", "And that is the secret of how rockets fly!", section="what", step=7),

    # ---------- 3. HOW IT WORKS ----------
    H("how", 3, "How does a rocket work?", "Part three. How does a rocket work?"),
    L("how", "Inside a rocket, there are special tanks that hold fuel and an oxidizer.", section="how", step=1),
    L("how", "Why does it need both?", section="how", step=1),
    L("how", "Because in space, there is not enough oxygen for burning.", section="how", step=2),
    L("how", "So the rocket carries not only fuel, but also an oxidizer that helps the fuel burn.", section="how", step=3),
    L("how", "When they react inside the engine, they create gas at a very high temperature.", section="how", step=4),
    L("how", "These gases rush out at high speed through a special nozzle at the bottom of the rocket.", section="how", step=5),
    L("how", "As a result, the rocket moves upward.", section="how", step=6),
    L("how", "What amazing physics, right?", section="how", step=6),

    # ---------- 4. LAUNCH ----------
    H("launch", 4, "The launch", "Part four. The launch."),
    L("launch", "Now, imagine the moment of a rocket launch.", section="launch", phase="pad"),
    L("launch", "The countdown begins:", section="launch", phase="pad"),
    L("launch", "Ten… nine… eight… seven…", section="launch", phase="pad",
      parts=["Ten", "Nine", "Eight", "Seven"], nums=[10, 9, 8, 7]),
    L("launch", "The engines are ignited.", section="launch", phase="ignite"),
    L("launch", "Three… two… one…", section="launch", phase="ignite",
      parts=["Three", "Two", "One"], nums=[3, 2, 1]),
    L("launch", "LIFTOFF!", "Liftoff!", section="launch", phase="liftoff", big="LIFTOFF!"),
    L("launch", "Smoke and flames surround the rocket.", section="launch", phase="fly"),
    L("launch", "Slowly, it rises from the ground and climbs higher and higher.", section="launch", phase="fly"),
    L("launch", "But this is not an easy journey.", section="launch", phase="fly"),
    L("launch", "Because Earth's gravity constantly pulls the rocket back down.", section="launch", phase="fly", gravity=True),
    L("launch", "That is why a rocket needs an enormous amount of power to reach space.", section="launch", phase="fly", gravity=True),
    L("launch", "Some rockets are made of several parts, called stages.", section="launch", phase="fly"),
    L("launch", "During the flight, stages that run out of fuel separate, and the rest of the rocket becomes lighter.", section="launch", phase="sep"),
    L("launch", "This way, it can keep on going.", section="launch", phase="sep"),

    # ---------- 5. IN SPACE ----------
    H("space", 5, "What happens in space?", "Part five. What happens after reaching space?"),
    L("space", "Finally, the rocket has reached space!", section="space", step=0),
    L("space", "So what does it do there?", section="space", step=0),
    L("space", "Some rockets deliver artificial satellites into Earth's orbit.", section="space", step=1),
    L("space", "Thanks to them, we watch TV, find our way with GPS, forecast the weather, and stay connected with every corner of the world.",
      section="space", step=2),
    L("space", "Other rockets carry astronauts to space stations.", section="space", step=3),
    L("space", "There, astronauts carry out scientific experiments and study the Earth.", section="space", step=3),
    L("space", "Humanity even sends research probes to the Moon, to Mars, and to planets much farther away.", section="space", step=4),
    L("space", "Space is still hiding many secrets!", section="space", step=4),

    # ---------- 6. FACTS ----------
    H("facts", 6, "5 fun facts about rockets", "Part six. Five fun facts about rockets."),
    L("facts", "Fact one: the history of rockets began in China, around the 9th century.",
      "Fact one: the history of rockets began in China, around the ninth century.",
      section="facts", fact=1, head="9th century", sub="China · gunpowder"),
    L("facts", "Fact two: in 1926, Robert Goddard launched the first liquid-fuel rocket.",
      "Fact two: in nineteen twenty-six, Robert Goddard launched the first liquid-fuel rocket.",
      section="facts", fact=2, head="1926", sub="Robert Goddard · liquid fuel"),
    L("facts", "Fact three: in 1957, the first artificial satellite was sent into space.",
      "Fact three: in nineteen fifty-seven, the first artificial satellite was sent into space.",
      section="facts", fact=3, head="1957", sub="Sputnik 1"),
    L("facts", "Fact four: rockets can move even in space, because they carry both fuel and an oxidizer with them.",
      section="facts", fact=4, head="Fuel + O₂", sub="burns even in space"),
    L("facts", "Fact five: some modern rockets can return to Earth and be used again and again.",
      section="facts", fact=5, head="Reusable", sub="they fly many times"),
    L("facts", "Isn't that amazing?", section="facts", fact=5, head="Reusable", sub="they fly many times", wow=True),

    # ---------- CONCLUSION ----------
    H("outro", 7, "Conclusion", "Conclusion."),
    L("outro", "So, the story of rockets began with simple fireworks and led to today's giant spacecraft.", section="outro", step=0),
    L("outro", "Over more than a thousand years, science and technology gave humanity the chance to explore space.", section="outro", step=0),
    L("outro", "Once, flying into space was only a dream.", section="outro", step=0),
    L("outro", "But today, that dream has come true!", section="outro", step=0),
    L("outro", "Would you like to travel to space?", section="outro", step=1, ask=True),
    L("outro", "Which planet would you choose: the Moon, Mars, or Saturn?", section="outro", step=1),
    L("outro", "Write it in the comments!", section="outro", step=2),
    L("outro", "If you enjoyed this video, don't forget to like and subscribe!", section="outro", step=3),
    L("outro", "See you next time!", section="outro", step=4),
    {"scene": "end", "section": "outro", "text": "", "tts": "The universe is waiting for you!"},
]
