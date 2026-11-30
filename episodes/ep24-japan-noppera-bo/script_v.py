# Ghosts of Asia - Episode 24: the Noppera-bo, the faceless ghost (Japan) - 2.1D survival version
# True facts used (read 2026-11-30):
#  - The noppera-bo is a Japanese yokai that looks like an ordinary person - until it shows its face, which is
#    completely smooth: no eyes, no nose, no mouth (Wikipedia "Noppera-bo"; yokai.jp "Nopperabo").
#  - Lafcadio Hearn's "Mujina" (Kwaidan, 1904): on the Kii-no-kuni-zaka slope in Akasaka, Tokyo, beside an old moat,
#    a merchant finds a young woman crying with her face hidden; she turns and strokes her face - it has no eyes, nose or
#    mouth. He runs to a soba seller's lantern, the soba seller asks "Was it like THIS?" and strokes his own face, which
#    becomes "like unto an Egg"... and the light goes out (Hearn, Kwaidan, Project Gutenberg / sacred-texts.com).
#  - In the old stories the faceless one is often a mujina (badger) or fox in disguise, and noppera-bo mostly love to
#    frighten people rather than hurt them (Wikipedia "Noppera-bo").
# Haruto, the delivery, Grandma's texts, the phone booth, the station run and the train twist are fiction.
PARTS = {
 "p1": [
  ("hook",    ["In Japan, if a girl is crying alone on this slope at night...",
               "never ask to see her face."], 0.6, True),
  ("setup",   ["Tokyo, Akasaka. Eleven fifty at night.",
               "Haruto has one last delivery, up an old slope called Kii-no-kuni-zaka.",
               "One goal: get there in four minutes."], 0.3, False),
  ("rule",    ["That morning, Grandma had texted him:",
               "Don't take the old slope at night. If a girl is crying there, don't stop.",
               "Never ask to see her face. And if you see one... run to the bright lights, where the people are."], 0.3, False),
  ("moat",    ["Halfway up, the streetlights flickered over the black water of the moat.",
               "And by the railing, a girl in a white kimono was crying.",
               "Her sleeve was over her face."], 0.4, True),
  ("mistake", ["He should have kept walking. But he stopped.",
               "Hey... are you okay? Show me your face.",
               "She lowered her sleeve. No eyes. No nose. No mouth."], 0.5, True),
  ("cliff",   ["He dropped his bike, ran, and hid in an old phone booth.",
               "Then the light went out... and a smooth, empty face pressed against the glass.",
               "Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Haruto is hiding in a phone booth.",
               "And the faceless girl is right outside."], 0.3, False),
  ("glass",   ["Her face slid slowly across the glass.",
               "Then she knocked. Tap. Tap. Tap.",
               "He burst out and ran up the slope, toward a red lantern."], 0.6, True),
  ("soba",    ["A soba stall. An old man, his back turned.",
               "Help me! I saw a girl... she had no face!",
               "The old man laughed softly. Was it... like THIS?"], 0.8, True),
  ("run",     ["And the lantern went out.",
               "Grandma's last rule: run to the bright lights, where the people are.",
               "Haruto ran all the way down to the station."], 0.3, True),
  ("twist",   ["He made the last train. Safe, he thought.",
               "Everyone was looking down at their phones.",
               "Then, all at once... they looked up."], 0.9, True),
  ("explain", ["This is the Noppera-bo of Japan, the faceless ghost.",
               "It looks like a normal person, until it shows you a face with no eyes, no nose, and no mouth.",
               "In 1904, Lafcadio Hearn wrote it down on this same slope: a crying girl, then a soba seller... with a face like an egg."], 0.5, False),
  ("outro",   ["Would YOU have stopped for her?", "Japanese friends, did your grandparents tell you about the Noppera-bo?"], 0.6, False),
 ],
}
SAY = {"Noppera-bo": "Noh-ppeh-rah-boh", "Kii-no-kuni-zaka": "Kee-ee no koo-nee zah-kah", "Haruto": "Hah-roo-toh",
       "Akasaka": "Ah-kah-sah-kah", "Lafcadio Hearn": "Laf-cah-dee-oh Hurn", "soba": "soh-bah"}
