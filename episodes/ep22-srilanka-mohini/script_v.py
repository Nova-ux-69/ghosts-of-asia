# Ghosts of Asia - Episode 22: Mohini, the woman in white with a baby (Sri Lanka) - 2.1D survival version
# True facts used (read 2026-11-29):
#  - Mohini is a Sri Lankan spirit seen at night as a beautiful woman in a white sari with long, loose hair, carrying
#    a baby (yamu.lk "Yakku to watch out for this Halloween"; Roar Media "Femme fatales: spirits believed to haunt our
#    island").
#  - "Cradling a babe in her arms, she would beseech the traveller to hold the infant while she tightens her loose
#    garment" - then she disappears with the child, and the man turns pale, gets a high fever and falls ill (Roar Media).
#  - A 1925 account says "her particular friends are cartmen" resting with their cattle by the roadside (Roar Media,
#    quoting L.A.D., 1925). People also tell of her being seen near bridges (D. Jayasinghe, "Ghosts", Medium 2022).
#  - Her name is shared with Mohini, the enchantress form taken by Vishnu in Hindu myth (Roar Media).
# Kasun, Aachchi, the estate road near Kurunegala, the tuk-tuk, the temple rule and the dawn pirith are fiction / story
# details (pirith chanting at dawn from temple loudspeakers is a real everyday Sri Lankan sound).
PARTS = {
 "p1": [
  ("hook",    ["In Sri Lanka, if a woman in a white sari stops you at night and asks you to hold her baby...",
               "Say no. Never take the baby."], 0.6, True),
  ("setup",   ["Near Kurunegala, Sri Lanka. Eleven forty at night.",
               "Kasun drives a tuk-tuk. His last fare left him on the old estate road.",
               "One goal: get home to his grandmother before midnight."], 0.3, False),
  ("rule",    ["Aachchi always warned him:",
               "On this road, Mohini waits by the old bridge. A woman in white, with a baby.",
               "Never stop for her. Never take the baby. If she follows you, run to the temple."], 0.3, False),
  ("bridge",  ["At the old bridge, a woman in white stood in his headlight.",
               "A baby was crying in her arms. Kasun didn't stop.",
               "Then the engine died. And the crying was now... behind him."], 0.4, True),
  ("mistake", ["On the back seat lay a little white bundle, crying.",
               "Please, she whispered. Hold my baby, just while I fix my sari.",
               "And Kasun picked it up."], 0.5, True),
  ("cliff",   ["It started to rain. He pulled the curtains down and held the baby tight.",
               "Then fingers slid along the canvas, right beside his face.", "Stay hidden... or run?"], 1.6, True),
 ],
 "p2": [
  ("recap",   ["Kasun is hiding in his tuk-tuk, holding her baby.",
               "And Mohini is right outside."], 0.3, False),
  ("peek",    ["The curtain lifted... and her face slid in, upside down.", "Give me... my baby."], 0.8, True),
  ("run",     ["Kasun jumped out and ran for the temple, with the baby in his arms.",
               "Behind him, her white sari flew over the road. Closer. And closer.",
               "And the baby got heavier with every step."], 0.4, True),
  ("temple",  ["At the temple gate, the dawn chanting began.",
               "Mohini stopped at the gate... and the baby was pulled from his arms.",
               "She melted into the mist, with her baby."], 0.4, True),
  ("twist",   ["At home, Aachchi touched his face. Child, you're burning with fever.",
               "Then she looked outside, and went pale.", "Kasun... who is sitting in your tuk-tuk?"], 0.9, True),
  ("explain", ["This is Mohini of Sri Lanka: a woman in white, with long loose hair and a baby.",
               "She asks a man to hold her baby while she fixes her sari. Then she vanishes with it, and he falls sick.",
               "A 1925 account says her favourite victims were cartmen, resting by the road."], 0.5, False),
  ("outro",   ["Would YOU have held the baby?", "Sri Lankan friends, did your Aachchi ever warn you about Mohini?"], 0.6, False),
 ],
}
SAY = {"Mohini": "Moh-hee-nee", "Kasun": "Kah-soon", "Aachchi": "Aach-chee", "Kurunegala": "Koo-roo-nay-gah-lah",
       "tuk-tuk": "took-took", "sari": "sah-ree"}
