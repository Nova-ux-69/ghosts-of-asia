# Ghosts of Asia - Episode 21: Yuki-onna, the snow woman (Japan) - 2.1D survival version
# True facts used (read 2026-11-29):
#  - Yuki-onna ("snow woman") is a yokai of Japanese folklore who appears on snowy nights: a tall, beautiful woman with
#    long black hair and blue lips, inhumanly pale or even transparent skin, usually in a white kimono; she "floats across
#    the snow, leaving no footprints", and some tales say she has no feet (Wikipedia "Yuki-onna").
#  - In many stories she kills travelers with her icy breath, leaving them frozen; some versions have her blow into
#    houses to kill sleepers (Wikipedia "Yuki-onna").
#  - Lafcadio Hearn, Kwaidan (1904): two woodcutters, old Mosaku and young Minokichi, shelter from a snowstorm in a hut;
#    she freezes Mosaku with her breath but spares Minokichi because he is young, on condition he never tells anyone.
#    Years later he marries O-Yuki, who never ages; when he tells her the story she reveals she was the snow woman
#    (Wikipedia "Yuki-onna"; Hearn, Kwaidan, sacred-texts.com).
# Sora, Daichi, Grandma's rules, the hut in Nagano, the rescue and the wife named Yuki are fiction (the wife twist
# follows Hearn's story).
PARTS = {
 "p1": [
  ("hook",    ["In Japan, if a woman in white walks out of a blizzard... look at the snow behind her.",
               "No footprints. Don't let her in."], 0.6, True),
  ("setup",   ["Nagano, in the Japanese Alps. Minus twelve degrees.",
               "Sora and his big brother Daichi are lost in a blizzard.",
               "One goal: reach the old hut before dark."], 0.3, False),
  ("rule",    ["Grandma always warned them:",
               "On snow nights, Yuki-onna walks the mountains. Her breath freezes you.",
               "Never let her in. Keep the fire burning. If she spares you... never tell."], 0.3, False),
  ("hut",     ["They reached the hut. Daichi lit the stove and fell asleep.",
               "Sora watched the firewood running out.",
               "Outside the window, something white stood in the snow."], 0.5, True),
  ("knock",   ["At two in the morning, someone knocked.",
               "Please... I'm so cold. Let me in.",
               "Sora looked at the snow by the door. No footprints."], 0.4, True),
  ("mistake", ["Then Daichi woke up, half asleep... and opened the door.",
               "The fire died. The snow blew in.", "And she leaned over Daichi... and breathed."], 0.4, True),
  ("cliff",   ["Sora hid under the bunk, holding his breath so she couldn't see it.",
               "Bare white feet stopped right in front of him.", "Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Sora is hiding under the bunk.",
               "And the snow woman is standing right in front of him."], 0.3, False),
  ("peek",    ["Frost crept across the floor... and touched his fingers.", "Then she knelt down... and looked at him."], 0.8, True),
  ("spare",   ["You are so young, she whispered. I will not take you.",
               "But never tell anyone what you saw tonight.",
               "And she was gone, in a gust of snow."], 0.4, True),
  ("dawn",    ["Sora kept the fire alive until dawn.",
               "The rescue team found them at sunrise.",
               "Daichi was frozen white... but still breathing."], 0.4, False),
  ("twist",   ["Years later, Sora married a quiet girl named Yuki.", "One snowy night, he finally told her the story.",
               "She smiled. I told you... never tell."], 1.0, True),
  ("explain", ["This is Yuki-onna, Japan's snow woman: tall and pale, with long black hair and a white kimono.",
               "Her icy breath freezes travelers. Some tales say she floats over the snow, leaving no footprints.",
               "In Lafcadio Hearn's 1904 book Kwaidan, she spares a young man... if he never tells."], 0.5, False),
  ("outro",   ["Would YOU have kept the secret?", "Japanese friends, did your grandma ever tell you about Yuki-onna?"], 1.0, False),
 ],
}
SAY = {"Yuki-onna": "Yoo-kee on-nah", "Yuki": "Yoo-kee", "Sora": "Soh-rah", "Daichi": "Dye-chee", "Nagano": "Nah-gah-no",
       "Kwaidan": "Kwye-dahn", "Lafcadio Hearn": "Laff-cah-dee-oh Hurn"}
