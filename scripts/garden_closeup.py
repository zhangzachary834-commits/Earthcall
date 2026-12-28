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


# Zach requested live synchronization and browsing through missing serials.
# Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 16:39 PST.
LIVE_AGENT = AGENT.replace('13:43', '16:39')
LIVE_TAG = 'liveSculptureCloseup'


def live(root):
    return room.load(root/room.MANIFEST).get(LIVE_TAG) == 1


def better_serial(rank, origin, best, forward):
    """First prefer the requested side, then nearness on that side, then wrap.
    Use positive comparisons throughout. A failed read cannot prove an order.
    """
    ahead, behind, nearer = (4, 3, 2) if forward else (2, 5, 4)
    def compare(left, op, right):
        return dict(kind=0, path=left, op=op, operandPath=right)
    new_side = compare(rank, ahead, origin)
    old_side = compare(best, ahead, origin)
    new_wrap = compare(rank, behind, origin)
    old_wrap = compare(best, behind, origin)
    closer = compare(rank, nearer, best)
    return dict(kind=4, children=[
        dict(kind=0, path=best, op=0, operand=dict(t='double', v=0.)),
        all_of(new_side, old_wrap), all_of(new_side, old_side, closer),
        all_of(new_wrap, old_wrap, closer)])


def synchronize(root):
    """Upgrade v1 on the staged room only. Preserve the old Law files for history."""
    manifest = room.load(root/room.MANIFEST)
    path = invite.saved(root, 'zones', g.SHOP)
    doc = room.load(path)
    if (manifest.get(TAG) != 1 or LIVE_TAG in manifest or
            manifest['author'] != AUTHOR or doc['owner'] != AUTHOR):
        raise ValueError('Expected the original close-up and workshop author')
    view, = [o for o in doc['world']['objects'] if o['objectID'] == VIEW]
    props = view['authoredProperties']
    for key in ('browseOrigin','browseEmpty','browseMatches'):
        if key in props:
            raise ValueError('Occupied search property '+key)
        props[key] = dict(t='double',v=0.)
    refs = doc['lawRefs']
    for key in ('solid-hide-ink','solid-previous-step','solid-previous-wrap','solid-next-step','solid-next-wrap'):
        refs.remove(key)
    templates = manifest['templates'][g.SHOP]
    def template(name):
        item, = [r for r in templates if r['identifier'] == name+'-'+g.W]
        return item
    brush = template('room-brush')
    actions = brush['law']['actionModel']['children']
    if actions[-1] != put(PREFIX+'position',(0.,-50.,0.)):
        raise ValueError('Repaint behavior changed')
    actions.pop()
    brush['injected_by'] += ' / '+LIVE_AGENT
    show = template('solid-view')
    match = show['law']['conditionModel']['children'][1]
    valid, winner = match['children']
    match['children'].append(dict(kind=0,path='browseMatches',op=0,operand=dict(t='double',v=1.)))
    show['injected_by'] += ' / '+LIVE_AGENT

    def declare(name, target, condition, commands, event=None, *, per_work=True):
        if per_work:
            name += '-'+g.W
        row = law(name,target,all_of(identity(target),condition),commands,event=event)
        row['injected_by'] = LIVE_AGENT
        if event:
            row['law']['scope'] = 0
        else:
            row['law']['activation'] = 1
        if per_work:
            templates.append(row)
        else:
            write(root,'law',name,row)
            refs.append(name)

    rank = g.work+'gallery.serial'
    # Rank using metadata only. A denied visual transfer must not make a
    # farther work win. The original template still guards final acquisition.
    eligible = all_of(eq(g.work+'shapeGardenGenerated',True),
                      eq(g.work+'gallery.edition',room.stamp(root)),
                      dict(kind=0,path=rank,op=4,operand=dict(t='double',v=0.)))
    tally = 'solid-rank-chosen'
    def publish(event):
        return dict(kind=10,eventType=event,publishSubject=VIEW)
    for forward, direction in enumerate(('previous','next')):
        event = 'solid-'+direction+'-requested'
        button_id = 'solid-'+direction
        reset = dict(kind=5,bindTogether=[
            cell(PREFIX+'browseOrigin', g.choice+'serial','copy'),
            cell(PREFIX+'cursor',PREFIX+'browseEmpty','copy'),
            cell(PREFIX+'browseMatches',PREFIX+'browseEmpty','copy')])
        phases = dict(kind=5,children=[publish(event),publish(tally),publish(BROWSE)])
        declare(button_id+'-search',button_id,identity(button_id),
                [dict(kind=5,afterWrite=[reset,phases])],'object-clicked',per_work=False)
        declare(button_id+'-rank',VIEW,
                all_of(eligible,better_serial(rank,'browseOrigin','cursor',forward)),
                [cell('cursor',rank,'copy')],event)
    # Duplicate winning serials are ambiguous. Neither copy may publish.
    declare('solid-count-winners',VIEW,all_of(eligible,winner),
            [dict(kind=1,path='browseMatches',operand=dict(t='double',v=1.))],tally)

    # Follow the original by ID AND birth serial. Never rely on the search
    # cursor after a refusal. Refresh visuals only, never the Home listing.
    writes = show['law']['actionModel']['children'][0]['afterWrite'][0]['bindTogether']
    visuals = [deepcopy(w) for w in writes if w['path'] in ('field.expr','field.extent','rotation','color')]
    if len(visuals) != 4:
        raise ValueError('Unexpected close-up projection')
    different = dict(kind=4,children=[dict(kind=0,path=w['path'],op=1,operandPath=g.work+w['path'])
                                     for w in visuals])
    selected = all_of(dict(kind=0,path='position.y',op=4,operand=dict(t='double',v=0.)),
                      eq(g.choice+'selected',g.W),dict(kind=0,path=g.choice+'serial',op=0,operandPath=rank),
                      valid,different)
    declare('solid-follow',VIEW,selected,[dict(kind=5,bindTogether=visuals)])
    doc['injected_by'] += ' / '+LIVE_AGENT
    manifest[LIVE_TAG] = 1
    room.store(path,doc)
    room.store(root/room.MANIFEST,manifest)


# Zach's next pass after live browsing. The view owns its visibility even
# when the host has retired every template for its former source.
# Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 20:14 PST.
WATCH_AGENT = LIVE_AGENT.replace('16:39', '20:14')
WATCH_TAG = 'guardedSculptureCloseup'


def guarded(root):
    return room.load(root/room.MANIFEST).get(WATCH_TAG) == 1


def guard(root):
    manifest = room.load(root/room.MANIFEST)
    path = invite.saved(root, 'zones', g.SHOP)
    doc = room.load(path)
    name = 'solid-hide-unverified'
    if (manifest.get(LIVE_TAG) != 1 or WATCH_TAG in manifest or
            manifest['author'] != AUTHOR or doc['owner'] != AUTHOR or name in doc['lawRefs']):
        raise ValueError('Expected the live workshop before adding the visibility guard')
    # Visual reads are intentionally absent. Refusing a color refresh does
    # not withdraw membership. An unresolved identity can hide the view but
    # cannot delete the original, unlist it or erase the selection cursor.
    source = all_of(eq('shapeGardenGenerated', True),
                    eq('gallery.edition', room.stamp(root)),
                    dict(kind=0,path='gallery.serial',op=0,operandPath=g.choice+'serial'),
                    dict(kind=0,path='offerKey',op=0,operandPath=g.choice+'selected'))
    found = dict(kind=9,beingKind=1,children=[source])
    visible = dict(kind=0,path='position.y',op=4,operand=dict(t='double',v=0.))
    row = law(name,VIEW,all_of(identity(VIEW),visible,dict(kind=5,children=[found])),
              [put('position',(0.,-50.,0.))])
    row['injected_by'] = WATCH_AGENT
    row['law']['activation'] = 1
    write(root,'law',name,row)
    doc['lawRefs'].append(name)
    doc['injected_by'] += ' / '+WATCH_AGENT
    manifest[WATCH_TAG] = 1
    room.store(path,doc)
    room.store(root/room.MANIFEST,manifest)
