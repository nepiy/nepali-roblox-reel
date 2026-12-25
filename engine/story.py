"""THE STORY: change everything here for a new reel.  The two lines below are only a test greeting.
LINES, in the order they are heard: id -> who speaks (a letter), the Nepali text, `say` = one romanised caption word for every spoken word
(add /Y yellow /R red /G green /O orange /B blue /P pink for colour), gap = quiet seconds before the line, speed = most speed-up allowed (1 to 1.4)."""
LINES=dict(
 a01=dict(who="A",text="नमस्ते! के छ खबर?",say="NAMASTE!/Y KE CHHA KHABAR?/G",gap=.5,speed=1.0),
 b01=dict(who="B",text="सबै ठिक छ!",say="SABAI THIK/Y CHHA!",gap=.35,speed=1.0),
)
END_HOLD=1.0      # seconds after the last word
VOICES={}         # letter -> voice name, id, model and delivery, once the user has chosen them
def SHOTS(c):
    """(shot name, light, start second), in order.  Tie starts to words, never to fixed seconds: c.AT[line], c.W(line, word number from 0), c.Z(line) = its end."""
    return [("1_wide","day",0),("2_her","day",c.AT["b01"]-.10)]
def MUSIC(c):
    """(from, to, picking, tune, drum, slowness): loudness 0 to 1; the music stops dead at every time in STOPS."""
    return [(0,c.END-.3,.6,.8,.45,1)]
def STOPS(c): return []
def EFFECTS(c):
    """(second, sound, dB against the voice, left/right -1..1).  Sounds: whoosh pop thud tick bell paper flap twang."""
    return [(c.START["2_her"]-.12,"whoosh",-20,0)]
def JOLTS(c): return []       # (second, strength): the picture shakes
def FLASHES(c): return []     # seconds: a soft white flash
FREEZE=None                   # e.g. lambda c:c.Z("b01")+.5 : the picture holds still from here
COVER=dict(shot="1_wide",at=.5,title=[("NAMASTE!",340,170,"#FFE12E")])      # words, height (keep 240-1680), size, colour
