"""Zach's 59 sculptures. Browse by birth serial without moving the Person or the works.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 13:43 PST.
"""
from copy import deepcopy

import garden_continuity as room
import garden_invite as invite
import garden_room as g
from garden_radiance_plates import dress_buttons
from home_exhibition_trial import button, put, all_of, eq
from home_swatch_trial import identity, value, law, write, AUTHOR
from law_transfers import cell

AGENT = 'Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 13:43 PST'
VIEW = 'solid-closeup'
PREFIX = '@ShapeGarden.'+VIEW+'.'
BROWSE = 'solid-browse-requested'
TAG = 'solidCloseup'


def applied(root):
    return room.load(root/room.MANIFEST).get(TAG) == 1


def install(root):
    manifest = room.load(root/room.MANIFEST)
    path = invite.saved(root, 'zones', g.SHOP)
    doc = room.load(path)
    rows = doc['world']['objects']
    controls = [('solid-previous', 'Previous', 292), ('solid-next', 'Next', 442), ('solid-away', 'Close', 592)]
    names = {VIEW, *(k for k, _, _ in controls)}
    if (TAG in manifest or manifest['author'] != AUTHOR or doc['owner'] != AUTHOR or
            any(o['objectID'] in names for o in rows)):
        raise ValueError('Unexpected workshop author or occupied close-up identifier')
    templates = manifest['templates'][g.SHOP]
    def template(name):
        record, = [r for r in templates if r['identifier'] == name+'-'+g.W]
        return record['law']
    select = template('room-select')
    valid = deepcopy(select['conditionModel']['children'][1])
    actions = deepcopy(select['actionModel']['children'])
    rows.append(dict(objectID=VIEW, shapeKind=0, authors=[AUTHOR], injected_by=AGENT,
                     authoredProperties={'authoring.person': value(AUTHOR), 'authoring.firstMover': value(AGENT),
                                         'cursor': dict(t='double', v=0.)},
                     transform=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,-50.,0.,1.]))
    for key, label, x in controls:
        button(doc,key,label,x,592,138,g.TEAL if key!='solid-away' else g.NAVY)
        rows[-1]['authoredProperties']['authoring.firstMover'] = value(AGENT)
        for item in (rows[-1],doc['materials'][-1]):
            item['injected_by'] = AGENT

    dress_buttons(dict(world=dict(objects=rows[-3:]), materials=doc['materials'][-3:]))

    def declare(name, target, when, commands, event='object-clicked'):
        r = law(name,target,all_of(identity(target),when),commands,event=event)
        r['law']['scope'] = 0
        r['injected_by'] = AGENT
        if event == BROWSE:
            templates.append(r)
        else:
            write(root,'law',name,r)
            doc['lawRefs'].append(name)

    cursor, selected, count = PREFIX+'cursor', g.choice+'serial', '@ShapeGarden.forge.count'
    hide = put(PREFIX+'position',(0.,-50.,0.))
    declare('solid-hide', 'solid-away', identity('solid-away'), [hide])
    # Invalidate an old projection on direct selection, repaint, or departure.
    for name in ('room-select','room-resume','room-brush'):
        template(name)['actionModel']['children'].append(hide)
    declare('solid-hide-return','room-back',identity('room-back'),[hide])
    declare('solid-hide-ink','home-apply-ink',identity('home-apply-ink'),[hide])

    def number(x):
        return dict(t='double', v=float(x))
    for key, delta in [('solid-previous',-1),('solid-next',1)]:
        # Read selection before publishing. Only the separate cursor changes
        # during the request, and the selection commits with the preview.
        wrap = (dict(kind=4,children=[dict(kind=0,path=selected,op=5,operandPath=count),
                                      dict(kind=0,path=selected,op=2,operand=number(1))]) if delta>0 else
                dict(kind=0,path=selected,op=3,operand=number(1)))
        for edge in (False, True):
            when = wrap if edge else dict(kind=5,children=[wrap])
            source = count if edge else selected
            advance = [] if edge else [dict(kind=1,path=cursor,operand=number(delta))]
            if edge and delta>0:
                advance = [dict(kind=0,path=cursor,operand=number(1))]
            request = dict(kind=10,eventType=BROWSE,publishSubject=VIEW)
            group = dict(kind=5,bindTogether=[cell(cursor,source,'copy')])
            declare(key+('-wrap' if edge else '-step'),key,when,
                    [dict(kind=5,afterWrite=[group,dict(kind=5,children=advance+[request])])])

    serial = dict(kind=0,path='cursor',op=0,operandPath=g.work+'gallery.serial')
    projection = [cell(k,g.work+k,'copy') for k in ('field.expr','field.extent','color')]
    projection.append(dict(kind=25,propertyName='copyOrientation',input=g.work+'rotation',path='rotation'))
    # Simply viewing a work never lists it or overwrites the Home exhibit.
    group = dict(kind=5,bindTogether=projection+[a for a in actions if a['kind']==8])
    success = [a for a in actions if a['kind']!=8]+[put('position',(0.,1.04,1.72))]
    declare('solid-view-'+g.W,VIEW,all_of(valid,serial),
            [dict(kind=5,afterWrite=[group,dict(kind=5,children=success)])],BROWSE)
    manifest[TAG] = 1
    doc['injected_by'] += ' / '+AGENT
    room.store(path,doc)
    room.store(root/room.MANIFEST,manifest)
