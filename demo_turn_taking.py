# Demo: barge-in turn taking state machine
state="speaking"
for event in ["user_speech","silence","reply"]:
    state={"user_speech":"listening","silence":"thinking","reply":"speaking"}[event]
    print(event,"->",state)
