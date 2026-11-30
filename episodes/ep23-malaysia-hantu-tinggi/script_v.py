# Ghosts of Asia - Episode 23: the Hantu Tinggi, the tall ghost (Malaysia) - 2.1D survival version
# True facts used (read 2026-11-30):
#  - Hantu Tinggi ("tall ghost") is a giant spirit of Malaysian folklore, said to be so tall that its body from the
#    waist up is hidden in the clouds; eye contact with it is said to bring a curse (Wikipedia "Hantu Tinggi").
#  - It is often mixed up with the Hantu Galah ("pole ghost"): a very tall, thin spirit of the forest (especially
#    bamboo) whose long legs look like tree trunks; it grows taller as you come near, and people who look up at it may
#    have their neck stuck that way; you should walk around its legs, never between them. Some versions say snapping
#    a stick drives it off. The stories are said to keep children from climbing trees / wandering at dusk
#    (theghostinmymachine.com "Hantu Galah: the pole ghost", 2025; Wikipedia).
#  - In 1900 W. W. Skeat's "Malay Magic" lists "Hantu Tinggi" ("Tall Demons") as a Malay name for giants.
# Danial, Atuk, Aina, the tea estate, the weighing shed and the twist are fiction; the Cameron Highlands tea hills and
# mossy forest are real places.
PARTS = {
 "p1": [
  ("hook",    ["In Malaysia, if two tall trees are standing in your path at night...",
               "don't walk between them. And never look up."], 0.6, True),
  ("setup",   ["Cameron Highlands, Malaysia. Seven forty at night.",
               "Danial missed the last lorry home from the tea factory.",
               "One goal: cross the tea hills before the fog closes in."], 0.3, False),
  ("rule",    ["His Atuk always warned him:",
               "In these hills lives the Hantu Tinggi. So tall, its head is in the clouds.",
               "Never walk between its legs. Never look up. The more you look, the taller it grows."], 0.3, False),
  ("forest",  ["The path dropped into the mossy forest. The fog got thicker.",
               "Then two pale trunks stood in the middle of the path.",
               "Trees... that weren't there this morning."], 0.4, True),
  ("mistake", ["Danial walked around them, eyes down.",
               "Then he heard breathing, far above him... and he looked up.",
               "It was looking back. And it was getting taller."], 0.5, True),
  ("cliff",   ["He ran, and hid under the old tea-weighing shed.",
               "Then the tin roof creaked... and long grey fingers curled under the edge.",
               "Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Danial is hiding under the shed.",
               "And the Hantu Tinggi is right above him."], 0.3, False),
  ("peek",    ["The fingers stopped. Then its face slid down under the roof, upside down.",
               "Look at me, Danial."], 0.8, True),
  ("eyes",    ["Then he remembered Atuk's last rule:",
               "Look only at your feet. And break something, loud.",
               "Eyes down, Danial crawled out into the tea."], 0.4, True),
  ("snap",    ["Huge grey feet stepped beside him in the fog.",
               "Look up, Danial. Just once.",
               "He grabbed a dry branch... and SNAPPED it."], 0.4, True),
  ("home",    ["The giant shrank back into the clouds. The fog lifted.",
               "And there were the lights of home."], 0.3, False),
  ("twist",   ["Next morning, his little sister stood at the window, looking up.",
               "Abang... why is that tree waving at me?"], 0.9, True),
  ("explain", ["This is the Hantu Tinggi of Malaysia, the tall ghost.",
               "Stories say it is so tall its body vanishes into the clouds, and looking it in the eye brings a curse.",
               "Its cousin, the Hantu Galah, has legs like tree trunks. Look up at it, and your neck may stay stuck."], 0.5, False),
  ("outro",   ["Would YOU have looked up?", "Malaysian friends, did your parents warn you about the Hantu Tinggi?"], 0.6, False),
 ],
}
SAY = {"Hantu Tinggi": "Hahn-too Ting-gee", "Hantu Galah": "Hahn-too Gah-lah", "Danial": "Dahn-yal", "Atuk": "Ah-took",
       "Abang": "Ah-bahng", "Cameron": "Camm-eron"}
