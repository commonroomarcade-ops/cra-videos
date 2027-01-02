import json
END="Come and play. Common Room Arcade dot com."
def film(n,title,tone,cover,cap,tags,ask,music,puzzle,scenes,shots):
    json.dump({"title":title,"tone":tone,"cover":cover,"cover_shot":next(i for i,s in enumerate(shots) if s.get("count")),"caption":f"{cap}\n\nPlay more puzzles: commonroomarcade.com\n\n{tags} #puzzle #brainteaser #animation","ask":ask,"music":music,"puzzle":puzzle,"scenes":scenes,"shots":shots},open(f"episodes/{n}.json","w"),indent=1,ensure_ascii=False)
S=lambda cam,lines=(),acts=(),pre=.1,post=.2,**k: {"cam":cam,"move":k.pop("move","in"),"pre":pre,"post":post,"lines":[list(l) for l in lines],"acts":[list(a) for a in acts],**k}
def sc(set_,time,cast,props=(),puzzle=None,lamp=1): return {"set":set_,"time":time,"weather":"clear","cast":cast,"props":list(props),"lamp":lamp,**({"puzzle":puzzle} if puzzle else {})}
count=lambda scene=1,**k: S("puzzle",scene=scene,count=4,pre=0,post=0,min=4.3,**k)
def end(who,lamp,other,scene=0): return S("wide",[(who,END)],[(lamp,"bulb",.35,1),(lamp,"mood",.4,"beam"),(lamp,"hop",.5,1),(other,"mood",.4,"happy")],.9,1.0,move="out",end=True,scene=scene)
# 3
film(303,"The king who has never won a single game","tender","Win this for|the pink side","The king has never won a game. Can you beat him too? Comment the column.","#connectfour #fourinarow","Comment the column",{"lead":"clarinet","key":7,"bpm":94},
 {"kind":"drop","board":["PP", "YP", "PP", "YYPP", "YPY", "PYYPY", "YY"],"answer":3},
 [sc("window","golden",{"king":{"at":[1.2,-1.1]},"pinky":{"at":[-1.15,-1.0],"turn":62}},["lamp","books"]),sc("window","golden",{},["lamp"],[0,-2.9,0])],
 [S("close:king",[("king","I have never won a single game.")],[("king","mood",0,"worried"),("king","look",0,-.4)]),
  S("puzzle",[("pinky","Pink needs four in a row. Where?")],scene=1),count(),
  S("puzzle",[("king","Ah. Well played.")],scene=1,reveal=True,pre=1.5,post=.3),
  S("close:pinky",[("pinky","You saw that coming, didn't you?")],[("pinky","mood",0,"flat")]),
  S("close:king",[("king","Of course. But winners always stay for another game.",)],[("king","mood",0,"soft"),("king","look",0,-.5),("king","mood",2.6,"beam")],.5,.7,ang=-5),
  end("pinky","pinky","king")])
# 4
film(304,"She lost one button. Keep your eye on it.","funny and warm","Follow|the button","Keep your eye on the button. Which cup is it under? Comment 1, 2 or 3.","#cupgame #shellgame","Comment your cup",{"lead":"marimba","key":2,"bpm":108},
 {"kind":"cups","thing":"button","start":2,"swaps":[[1,2],[2,3],[1,3],[1,2],[1,3]],"answer":1},
 [sc("stove","golden",{"steam":{"at":[.55,-.95]},"mitten":{"at":[-1.35,-1.5]}},["cups"]),sc("stove","golden",{},[],[0,-1.15,0])],
 [S("close:mitten",[("mitten","Watch my button. It's the only one I've got.")],[("mitten","mood",0,"worried")]),
  S("puzzle",scene=1,show=True,min=1.7),S("puzzle",scene=1,shuffle=True,min=3.7),count(),
  S("puzzle",[("steam","There it is!")],scene=1,reveal=True,pre=.6,post=.4),
  S("close:mitten",[("mitten","I used to have two.")],[("mitten","mood",0,"sad"),("mitten","look",0,.5)]),
  S("two",[("steam","One's plenty, love. That's how you know which is yours.")],[("steam","mood",0,"soft"),("steam","look",0,-.5),("mitten","mood",1.8,"happy")],.3,.6),
  end("steam","mitten","steam")])
# 5
film(305,"How much is the duck?","funny and warm","How much is|the duck?","Work out the price of the duck. Comment the number.","#mathspuzzle #maths","Comment the number",{"lead":"kalimba","key":5,"bpm":100},
 {"kind":"sums","rows":[["lemon","lemon",10],["lemon","cup",8],["cup","duck",5]],"ask":"duck","answer":2},
 [sc("shelf","golden",{"crumbs":{"at":[1.15,-.7]},"admiral":{"at":[-1.15,-.75]}},["die"]),sc("shelf","golden",{},[],[0,-.9,0])],
 [S("close:crumbs",[("crumbs","I've put a price on everything in the room.")],[("crumbs","mood",0,"happy")]),
  S("puzzle",[("crumbs","So how much is the duck?")],scene=1),count(),
  S("puzzle",[("crumbs","Two!")],scene=1,reveal=True,pre=.45,post=.6),
  S("close:admiral",[("admiral","Two? Is that all I'm worth?")],[("admiral","mood",0,"worried"),("admiral","look",0,.5)]),
  S("close:crumbs",[("crumbs","It's all the money I have.")],[("crumbs","mood",0,"soft"),("crumbs","look",0,-.5)],.5,.5,ang=-5),
  S("close:admiral",[],[("admiral","mood",0,"wide"),("admiral","mood",.5,"happy"),("admiral","look",0,.5)],0,0,min=1.5),
  end("crumbs","admiral","crumbs")])
# 6
film(306,"Nobody ever sits next to a cactus","tender","Win this|for pink","One move wins it. Comment the square, 1 to 9.","#tictactoe #noughtsandcrosses","Comment the square",{"lead":"flute","key":0,"bpm":98},
 {"kind":"ttt","cells":"...XOXXOO","answer":1},
 [sc("gate","day",{"prickle":{"at":[1.1,-.1]},"mitten":{"at":[-1.35,-.35]}}),sc("gate","day",{},[],[0,-.5,0])],
 [S("close:prickle",[("prickle","Nobody ever sits next to me.")],[("prickle","mood",0,"sad"),("prickle","look",0,-.4)]),
  S("puzzle",[("mitten","Noughts and crosses? Pink's turn. Where do I win?")],scene=1),count(),
  S("puzzle",[("mitten","Three in a row!")],scene=1,reveal=True,pre=.9,post=.3),
  S("two",[("mitten","Is that seat taken?"),("prickle","I'm a cactus.",.35)],[("mitten","mood",0,"happy"),("prickle","mood",0,"worried")],.2,.3),
  S("close:mitten",[("mitten","I'm a glove.")],[("mitten","mood",0,"soft"),("mitten","mood",.9,"beam")],.35,.8),
  end("mitten","prickle","mitten")])
# 7
film(307,"His cousins are trying to tell him something","quiet wonder","What time|comes next?","Four clocks, one pattern. What time comes next? Comment A, B or C.","#patterns #iqtest","Comment A, B or C",{"lead":"celesta","key":3,"bpm":92},
 {"kind":"next","times":[3,4.5,6,7.5],"options":[8,9,10.5],"answer":"B"},
 [sc("window","night",{"tock":{"at":[1.2,-1.1]},"frost":{"at":[-1.15,-1.2]}},["lamp","books"]),sc("window","night",{},["lamp"],[0,-2.9,0])],
 [S("close:tock",[("tock","My cousins are trying to tell me something.")],[("tock","mood",0,"worried"),("tock","look",0,-.5)]),
  S("puzzle",[("frost","Ooh. What time comes next?")],scene=1),count(),
  S("puzzle",[("tock","Nine o'clock!")],scene=1,reveal=True,pre=.8,post=.3),
  S("close:frost",[("frost","What happens at nine o'clock?")],[("frost","mood",0,"happy"),("frost","look",0,.5)],ang=5),
  S("close:tock",[("tock","Nothing. I just like it when somebody asks.")],[("tock","mood",0,"soft"),("tock","look",0,-.5),("tock","mood",2.4,"beam")],.5,.7,ang=-5),
  end("frost","frost","tock")])
# 8
film(308,"Who ate the missing domino?","funny and warm","Which one|fits the gap?","Which domino fits the gap? Comment A, B or C.","#dominoes #logic","Comment A, B or C",{"lead":"marimba","key":9,"bpm":106},
 {"kind":"domino","left":[2,4],"right":[1,6],"options":[[4,3],[1,5],[1,4]],"answer":"C"},
 [sc("stove","day",{"crumbs":{"at":[-1.2,-1.1]},"steam":{"at":[1.0,-.95]}},["die"]),sc("stove","day",{},[],[0,-1.1,0])],
 [S("close:crumbs",[("crumbs","A domino is missing, and it wasn't me.")],[("crumbs","mood",0,"worried"),("crumbs","look",0,.6),("crumbs","look",1.3,-.6)]),
  S("puzzle",[("steam","Which one fits the gap?")],scene=1),count(),
  S("puzzle",[("steam","C! Both ends match.")],scene=1,reveal=True,pre=.8,post=.3),
  S("close:steam",[("steam","Crumbs. Did you toast the old one?")],[("steam","mood",0,"flat"),("steam","look",0,-.5)]),
  S("close:crumbs",[("crumbs","It looked cold.")],[("crumbs","mood",0,"sad"),("crumbs","look",0,.4)],.5,.5,ang=5),
  S("close:steam",[("steam","Come here, you.")],[("steam","mood",0,"soft"),("steam","mood",.9,"beam"),("steam","puff",.3,1)],.2,.6,ang=-5),
  end("crumbs","steam","crumbs")])
# 9
film(309,"One thing changed. He can't remember what.","funny and warm","What|changed?","Nine things. One of them changes. Comment the number.","#memorygame #spotthedifference","Comment the number",{"lead":"vibes","key":10,"bpm":96},
 {"kind":"changed","toys":["cup","star","book","apple","heart","die","mushroom","candle","pawn"],"becomes":"lemon","answer":4},
 [sc("shelf","dusk",{"frost":{"at":[1.15,-.6]},"admiral":{"at":[-1.15,-.75]}},["die"]),sc("shelf","dusk",{},[],[0,-.9,0])],
 [S("close:frost",[("frost","I forget everything. You'll have to help me.")],[("frost","mood",0,"worried")]),
  S("puzzle",[("admiral","Nine things. Look carefully.")],scene=1,post=1.5),S("puzzle",scene=1,hide=True,min=1.5),count(),
  S("answer",[("admiral","The apple's gone! It's the lemon again.")],scene=1,reveal=True,pre=.4,post=.4),
  S("close:frost",[("frost","Do I know him?")],[("frost","mood",0,"worried"),("frost","look",0,-.5)],ang=-5),
  S("close:admiral",[("admiral","He remembers you.")],[("admiral","mood",0,"soft"),("admiral","look",0,.5)],.4,.6,ang=5),
  end("admiral","frost","admiral")])
# 10
film(310,"She's been one move from winning for years","quiet wonder","One move|wins. Which?","The pink knight moves and wins at once. Comment A, B or C.","#chess #chesspuzzle","Comment A, B or C",{"lead":"piano","key":8,"bpm":90},
 {"kind":"chess","fen":"r4brk/6pp/8/4N3/8/8/PP3PPP/6K1 w - - 0 1","piece":"e5","moves":["d7","g6","f7"],"answer":"C"},
 [sc("window","dawn",{"pinky":{"at":[-1.15,-1.0],"turn":62},"king":{"at":[1.2,-1.1]}},["lamp","books"]),sc("window","dawn",{},[],[0,-3.2,0])],
 [S("close:pinky",[("pinky","I've been one move from winning for years.")],[("pinky","mood",0,"worried")]),
  S("puzzle",[("king","The pink knight moves. Which square wins?")],scene=1),count(),
  S("puzzle",[("king","Checkmate. Beautiful.")],scene=1,reveal=True,pre=.85,post=.3),
  S("close:king",[("king","You could have played that any day.")],[("king","mood",0,"flat"),("king","look",0,-.5)]),
  S("close:pinky",[("pinky","Then we'd have stopped playing.")],[("pinky","mood",0,"soft")],.5,.9),
  end("king","pinky","king")])
