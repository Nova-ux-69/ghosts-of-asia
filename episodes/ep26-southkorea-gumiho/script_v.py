# Ghosts of Asia - Episode 26: the Gumiho (South Korea) - 2.1D survival version
# True facts used (read 2026-12-01):
#  - The gumiho / kumiho (구미호) is the nine-tailed fox of Korean folklore; "it may take on another form, often that of a
#    beautiful woman" (Korea.net / MCST "What is a gumiho?", 2022; Wikipedia "Kumiho": "often portrayed in the form of
#    heretical Buddhist monks or beautiful women").
#  - The fox bead (yeowu guseul): "It is how the gumiho absorbs energy from a victim"; the fox "usually slips the bead into
#    and retrieves it from a victim's mouth"; whoever swallows it "may receive great knowledge or superpowers" (MCST 2022).
#    In Jeon Woo-chi-jeon the scholar takes the fox's marble, swallows it and gains supernatural powers (Wikipedia).
#  - Foxes appear in Korea's oldest histories, the Samguk Sagi and the Samguk Yusa (Wikipedia "Kumiho").
#  - Goryeo: the monk Shin Don (1322-1377) was called an old fox spirit because he "ate black chickens and white horses and
#    was afraid of yellow dogs" (Wikipedia "Kumiho").
#  - "Count the tails in her shadow" is Grandma's rule in this story (fiction), not a sourced fact.
# Min-jun, Halmeoni, Nureongi the yellow dog, the Daljae pass and the village are fiction.
PARTS = {
 "p1": [
  ("hook",    ["In Korea, if a beautiful woman asks you to walk her over the mountain at night...",
               "look at her shadow. And count the tails."], 0.6, True),
  ("setup",   ["Gangwon Province. Midnight. Min-jun missed the last bus to Grandma's village.",
               "Four kilometers over the Daljae pass. On foot.",
               "Halmeoni called: Walk fast. And talk to no one on that mountain."], 0.3, False),
  ("rule",    ["Remember my rule, she said. Foxes walk that pass.",
               "If a woman in white asks to walk with you, look at her shadow.",
               "And if you're in trouble... get to the yellow dog."], 0.3, False),
  ("pass",    ["Red maple leaves fell on the empty road.",
               "At the old shrine, the five-color cloths moved... with no wind.",
               "And something white was walking in the trees, beside him."], 0.4, True),
  ("woman",   ["At the bus stop on the top of the pass, a woman in a white hanbok was waiting.",
               "It's so dark. Will you walk me down the mountain?",
               "Min-jun looked at her shadow. One tail. Three. Nine."], 0.5, True),
  ("cliff",   ["He ran, and hid behind the stone shrine.",
               "Her footsteps stopped. Right beside him.",
               "Then a glowing bead rolled to his feet. Pick it up... or stay still?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Min-jun is hiding behind the shrine.",
               "And her glowing bead just rolled to his feet."], 0.3, False),
  ("bead",    ["He grabbed it. Her tails flickered like a dying light.",
               "Give it back, she screamed!",
               "And he ran down the mountain, the bead burning in his fist."], 0.6, True),
  ("field",   ["Nine shadows raced beside him across the rice field.",
               "Faster. Closer.",
               "Then Grandma's gate flew open... and the yellow dog charged out barking."], 0.4, True),
  ("gate",    ["The fox stopped dead. Halmeoni slammed the gate.",
               "All night, something scratched at the wood and whispered: give it back.",
               "When the rooster crowed, it was gone."], 0.4, False),
  ("twist",   ["In the morning, Halmeoni made him hot rice soup, smiling.",
               "But the yellow dog would not stop barking at her.",
               "And her shadow on the wall... had nine tails."], 0.9, True),
  ("explain", ["This is the Gumiho, the nine-tailed fox of Korean folklore.",
               "It often takes the shape of a beautiful woman. Its power lives in a glowing bead.",
               "And an old Goryeo story says a fox spirit was afraid of yellow dogs."], 0.5, False),
  ("outro",   ["Would YOU have picked up the bead?", "Korean friends, did your halmeoni ever warn you about the gumiho?"], 0.6, False),
 ],
}
import os as _os
if _os.environ.get("ONLY"):
    PARTS = {_os.environ["ONLY"]: PARTS[_os.environ["ONLY"]]}
SAY = {"Min-jun": "Min-joon", "Halmeoni": "Hahl-muh-nee", "halmeoni": "hahl-muh-nee", "Daljae": "Dahl-jeh",
       "Gangwon": "Gahng-won", "hanbok": "hahn-bok", "Gumiho": "Goo-mee-ho", "gumiho": "goo-mee-ho", "Goryeo": "Go-ryuh"}
