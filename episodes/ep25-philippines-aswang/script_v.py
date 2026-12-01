# Ghosts of Asia - Episode 25: the Aswang (Philippines) - 2.1D survival version
# True facts used (read 2026-12-01):
#  - "Aswang" is the umbrella name for the shape-shifting night creatures of Philippine folklore; Spanish colonists of the
#    16th century already noted it was "the most feared" of them (Wikipedia "Aswang", quoting Fr. Juan de Plasencia, 1589).
#  - By day it looks like an ordinary person, often a neighbour; at night it turns into a creature, "most commonly a dog,
#    but a cat or pig is also possible"; tailless dogs, cats and pigs are said to be aswang in disguise (Wikipedia
#    "Aswang"; folklore.usc.edu "Aswang - Legend").
#  - It is especially linked to Capiz on Panay in the Western Visayas, called its "hometown" (Wikipedia "Aswang").
#  - "An aswang in disguise can be detected by seeing if your reflection in the creature's eye is inverted" (Wikipedia).
#  - Protections: salt, spices, holy objects, the tail of a stingray; aswang fear light, so wakes were kept brightly lit;
#    garlic hung on doors (Wikipedia "Aswang"; GMA News "Your kontra-aswang starter pack", 2020).
#  - The tik-tik night call: told as a folk belief only ("Lola says loud = far, soft = near"), not as a sourced fact.
# Migo, Lola, Manang Celia, Lolo Ben's wake, the candles and the sari-sari store are fiction.
PARTS = {
 "p1": [
  ("hook",    ["In the Philippines, if you hear tik-tik-tik at night...",
               "and it gets QUIETER... it's already next to you."], 0.6, True),
  ("setup",   ["Capiz. Midnight, at Lolo Ben's wake.",
               "The candles by his coffin must never go out.",
               "Migo must bring new candles from the store before the last one dies."], 0.3, False),
  ("rule",    ["At the gate, Lola put salt and garlic in his pocket.",
               "Aswangs come to wakes. Tik-tik loud means far. Soft means near.",
               "If you see yourself upside down in someone's eyes... run back to the light."], 0.3, False),
  ("cane",    ["The road to the store cuts through the sugarcane.",
               "Tik-tik-tik. Loud. Far away.",
               "Then a black dog with no tail stepped out of the cane... and followed him."], 0.4, True),
  ("store",   ["At the closed store, a kind lady sat smiling. Manang Celia.",
               "Which house is the wake, hijo? I want to visit.",
               "He told her. Then he looked into her eyes... and saw himself, upside down."], 0.5, True),
  ("cliff",   ["He ran into the sugarcane and hid.",
               "Tik... tik... tik. Softer. And softer.",
               "Then nothing at all. Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Migo is hiding in the sugarcane.",
               "And the tik-tik has gone quiet."], 0.3, False),
  ("salt",    ["Something sniffed through the stalks. A long shadow stood up on two legs.",
               "He threw Lola's salt. It screamed!",
               "And he ran, with the candles in his hand."], 0.6, True),
  ("loud",    ["Then the tik-tik got LOUD again. Far away.",
               "Far away... in the direction of the wake.",
               "He had told her which house it was."], 0.4, True),
  ("wake",    ["He burst in and lit every candle. Lola switched on every light.",
               "All night, a dog with no tail walked around the edge of the light.",
               "At sunrise, the church bell rang. And it was gone."], 0.4, False),
  ("twist",   ["In the morning, Manang Celia came with hot coffee, smiling.",
               "Migo looked into her eyes.",
               "Upside down."], 0.9, True),
  ("explain", ["This is the Aswang, the most feared creature in Philippine folklore.",
               "By day, it looks like a normal neighbor. At night, it can become a dog, a pig or a cat.",
               "Capiz is called its hometown. Old tales say salt drives it away, and in its eyes, your reflection is upside down."], 0.5, False),
  ("outro",   ["Would YOU have told her the house?", "Filipino friends, did your Lola warn you about the tik-tik?"], 0.6, False),
 ],
}
SAY = {"Capiz": "Kah-peez", "Migo": "Mee-go", "Lolo": "Loh-loh", "Lola": "Loh-lah", "Manang": "Mah-nahng",
       "hijo": "ee-ho", "Aswangs": "Ahs-wahngs", "Aswang": "Ahs-wahng", "Celia": "Seh-lyah"}
