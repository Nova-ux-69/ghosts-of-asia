# Ghosts of Asia - Episode 28: the Rokurokubi (Japan, Kiso Valley) - 2.1D survival version
# True facts used (read 2026-12-02):
#  - Rokurokubi (ろくろ首) is a yokai of Japanese folklore. There is a type whose neck stretches and another whose head
#    detaches and flies around (nukekubi) (Wikipedia "Rokurokubi"). By day she "looks just like an ordinary woman"
#    (nippon.com "Rokurokubi", Cultural Snapshots).
#  - "Starting in the Edo period, tales were written about people's necks stretching when they were asleep" (Wikipedia);
#    the tales became especially popular in the Edo period (1603-1868) (nippon.com). Early books: Sorori Monogatari (1663),
#    Shokoku Hyaku Monogatari (1677), Kokon Hyaku Monogatari Hyoban (1686).
#  - A Bunka-era (1804-1818) kaidan tells of a rokurokubi who "would lick the oil of paper lanterns" while asleep, and in
#    Kokon Hyaku Monogatari Hyoban (1686) an innkeeper's wife has a line around her neck; villagers in another tale
#    "wore scarves to cover a line around their necks" (Wikipedia).
#  - Lafcadio Hearn's Kwaidan (1904) has the story "Rokuro-Kubi": a priest stays the night with a family in the mountains
#    and finds their headless bodies while the heads fly about outside.
#  - The guest-book rules (never touch the neck, leave before she wakes), the inn, Tsumago-juku as the setting of this
#    story, Ren, the landlady and the bus twist are fiction. Tsumago is a real Edo-period post town on the Nakasendo.
PARTS = {
 "p1": [
  ("hook",    ["In Japan, if the lamp oil in your inn burns down by itself...",
               "don't fall asleep."], 0.6, True),
  ("setup",   ["Kiso Valley, eleven P.M. Ren missed the last bus in the old post town of Tsumago.",
               "Only one inn still had its lantern lit.",
               "The kind landlady wore a scarf... even indoors."], 0.3, False),
  ("rule",    ["In the drawer of his room, Ren found an old guest book.",
               "If the lamp oil goes down by itself, she is drinking it.",
               "Never touch her neck. And leave before she wakes."], 0.3, False),
  ("lamp",    ["Two A.M. A soft slurping sound woke him up.",
               "The lamp oil was half gone.",
               "And on the paper door... the shadow of a neck. Longer, and longer."], 0.4, True),
  ("mistake", ["Ren slid the door open, just a crack.",
               "A pale neck ran along the hallway ceiling, like a rope.",
               "Then the old floor creaked under his foot. And her eyes opened."], 0.5, True),
  ("cliff",   ["He hid in the futon closet and held his breath.",
               "Something slid across the tatami... like a long, cold rope.",
               "The closet door opened an inch. Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Ren is hiding in the futon closet.",
               "And the landlady's head is right outside."], 0.3, False),
  ("closet",  ["Are you awake... guest?",
               "Ren shut his eyes and breathed slowly, as if he was asleep.",
               "Her cold hair brushed his cheek. Then the head slid away."], 0.6, True),
  ("stairs",  ["The only way out was down the stairs,",
               "where her long, pale neck lay across every step.",
               "Never touch her neck. One step. Two. Three."], 0.4, True),
  ("door",    ["At the front door, her body knelt asleep, the neck rising from it into the dark.",
               "Ren slid the door open. The wind chime rang.",
               "Upstairs, a scream. He ran through the rain, and caught the first bus at dawn."], 0.4, False),
  ("twist",   ["On the bus, a sleepy schoolgirl leaned on his shoulder.",
               "Her scarf slipped. A thin line ran all around her neck.",
               "And slowly... her head began to rise."], 0.9, True),
  ("explain", ["This is the Rokurokubi of Japanese folklore: by day, an ordinary woman.",
               "Edo-period tales say her neck stretches far across the room while she sleeps.",
               "Some licked the oil from paper lanterns. Some hid a line around the neck."], 0.5, False),
  ("outro",   ["Would YOU have stepped over the neck?", "Japanese friends, did your grandma tell you about the rokurokubi?"], 0.6, False),
 ],
}
import os as _os
if _os.environ.get("ONLY"):
    PARTS = {_os.environ["ONLY"]: PARTS[_os.environ["ONLY"]]}
SAY = {"Rokurokubi": "Roh-koo-roh-koo-bee", "rokurokubi": "roh-koo-roh-koo-bee", "Tsumago": "Tsoo-mah-go",
       "Kiso": "Kee-so", "Ren ": "Renn ", "Ren.": "Renn.", "tatami": "tah-tah-mee", "futon": "foo-tonn"}
