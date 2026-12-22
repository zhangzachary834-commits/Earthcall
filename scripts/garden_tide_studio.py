"""Tide Studio, a trusted First Mover for the Garden Room invitation trial.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-22T13:08:30-08:00.
"""
import math

import author_home_neighbors as art
import home_swatch_trial as sw
from home_exhibition_trial import button, eq, put


def seascape(bounds, shift):
    """A piecewise field of moonlight, headlands and water in the supplied frame."""
    u,v,w,h = bounds
    field = art._single_color_field((.08,.12,.28))
    pieces = field["v"]["astDefinition"]["pieces"]
    def strip(x,y,right,bottom,color):
        pieces.insert(-1,dict(mathNode=art._vec3_math_node(color),
            where=art._rect_where_node(u+w*x,v+h*y,u+w*right,v+h*bottom)))
    for i in range(48):
        y = (i+.5)/48
        dx = .11*math.sqrt(1-(2*y-1)**2)
        strip(.64-dx,.17+.22*i/48,.64+dx,.17+.22*(i+1)/48,(1,.91,.64))
    for i in range(14):
        x = .64+.036*math.sin(i*2+shift)
        dx = .04+.006*i
        strip(x-dx,.55+.03*i,x+dx,.556+.03*i,(1,.79,.52))
    for i in range(56):
        x = i/56
        top = .40+.08*math.sin(6*x-1.6)+.03*math.sin(17*x)
        strip(x,top,x+1/56,.53,(.21,.16,.35))
        for j,rgb in enumerate(((.50,.64,.77),(.15,.48,.62),(.13,.32,.54),(.09,.20,.4))):
            y = .59+.11*j+.035*math.sin(10*x+shift+2*j)
            strip(x,y,x+1/56,y+.014,(.59,.88,.85))
            strip(x,y+.014,x+1/56,.70+.11*j,rgb)
    for y,rgb in ((.12,(.22,.17,.43)),(.24,(.42,.26,.59)),(.36,(.78,.36,.54)),
                  (.53,(1,.59,.42)),(1,(.25,.59,.73))):
        strip(0,0,1,y,rgb)
    return field


def tide_studio(bounds, declare, catalogs=False):
    name = "TideStudio"
    member = "tide-window"
    path = "@"+name+"."+member+"."
    source = sw.data_object(member,{"available":True})
    props = source["authoredProperties"]
    props.update(sea=seascape(bounds,0),calm=seascape(bounds,0),swell=seascape(bounds,2.7))
    offer = sw.relation(name,member,"presents-A")
    offer["authoredProperties"] = {"offer."+key:sw.value(text) for key,text in {
        "contract":"screen-vector-v2","key":"A","caption":"Hang tide","field":"sea",
        "available":"available","open":"Tide Studio","return":"tide-back",
        "continuation":"live"}.items()}
    offer["authoredProperties"].update({"authoring.person":sw.value(sw.AUTHOR),
                                       "authoring.firstMover":sw.value(sw.INJECTOR)})
    doc = sw.zone(name,[source],[],[offer])
    button(doc,"tide-title","TIDE STUDIO    /    Moonlit water",196,60,448,(.14,.20,.32))
    for key,label,y in (("calm","Ebb",162),("swell","Flow",222)):
        handle = "tide-"+key
        button(doc,handle,label,704,y,260,(.09,.35,.42))
        declare(doc,handle+"-change",handle,sw.identity(handle),
                [sw.cell(path+"sea",path+key,"copy")],"object-clicked")
    button(doc,"tide-offer","Unlist tide",704,326,260,(.56,.28,.12))
    declare(doc,"tide-toggle","tide-offer",sw.identity("tide-offer"),
            [art._flip_bool_map(path+"available")],"object-clicked")
    for on in (True,False):
        declare(doc,"tide-label-"+str(on).lower(),"tide-offer",eq(path+"available",on),
                [put("displayName","Unlist tide" if on else "List tide")],level=True)
    button(doc,"tide-note","Unlisting keeps existing pins live",704,386,360,(.14,.20,.32))
    button(doc,"tide-back","Save & Home",704,532,260,(.09,.35,.42))
    if catalogs:
        add_almanac(doc,bounds,declare)
    return doc


def add_almanac(doc,bounds,declare):
    import uuid
    series = str(uuid.uuid4())
    selector = sw.data_object("tide-almanac",{"offeredKey":""})
    selector["authoredProperties"]["offerPage"] = dict(t="double",v=0.)
    doc["world"]["objects"].append(selector)
    edge = sw.relation(doc["identifier"],"tide-almanac","offers-collection")
    spec = dict(contract="ascending-live-vector-v1",group="series",scope=series,
                member="isStudy",listed="published",key="plate",rank="sequence",
                field="horizon",caption="Next tide")
    edge["authoredProperties"] = {"collection."+k:sw.value(v) for k,v in spec.items()}
    doc["formationRelations"].append(edge)
    # Deliberately reuse Atelier keys and reverse insertion order relative to rank.
    for key,rank,x,label,shift in (("A",20,704,"Dusk",1.1),("B",10,888,"Frost",4.2)):
        handle = "plate-"+key
        source = sw.data_object(handle,dict(series=series,isStudy=True,published=True,plate=key))
        horizon = seascape(bounds,shift)
        for piece in horizon["v"]["astDefinition"]["pieces"]:
            node = piece["mathNode"]
            r,g,b = (c["scalarForm"]["terms"][0]["c"] for c in node["children"])
            piece["mathNode"] = art._vec3_math_node((r*.94,g*.60,b*.95) if key=="A" else (b*.74,g,r))
        source["authoredProperties"].update(sequence=dict(t="double",v=float(rank)),horizon=horizon)
        doc["world"]["objects"].append(source)
        toggle = "list-"+handle
        button(doc,toggle,"Unlist "+label,x,454,176,(.09,.35,.42))
        gate = "@"+doc["identifier"]+"."+handle+".published"
        declare(doc,toggle+"-toggle",toggle,sw.identity(toggle),[art._flip_bool_map(gate)],"object-clicked")
        for on in (True,False):
            declare(doc,toggle+"-"+str(on).lower(),toggle,eq(gate,on),
                    [put("displayName",("Unlist " if on else "List ")+label)],level=True)
