import networkx as nx
from collections import defaultdict
from django.db.models import Q
from .models import Transaction

def build_transaction_graph(customer_id=None, depth=2, max_nodes=80):
    G = nx.DiGraph()
    txns = Transaction.objects.select_related('sender','receiver').all().order_by('-timestamp')
    if customer_id:
        # collect neighborhood
        seed_ids = {int(customer_id)}
        frontier = {int(customer_id)}
        included_ids = set()
        for _ in range(depth):
            if not frontier:
                break
            qs = txns.filter(Q(sender_id__in=frontier) | Q(receiver_id__in=frontier))[:500]
            next_frontier = set()
            for t in qs:
                included_ids.add(t.id)
                if t.sender_id: next_frontier.add(t.sender_id)
                if t.receiver_id: next_frontier.add(t.receiver_id)
            frontier = next_frontier - seed_ids
            seed_ids |= next_frontier
        txns = txns.filter(id__in=included_ids)[:500]
    else:
        txns = txns[:300]

    edge_map = defaultdict(lambda: {'count':0,'total':0.0,'txns':[],'suspicious':0})
    for t in txns:
        s = f"C{t.sender_id}" if t.sender_id else f"ACCT:{t.source_account_id or 'EXT'}"
        r = f"C{t.receiver_id}" if t.receiver_id else f"ACCT:{t.destination_account_id or 'EXT'}"
        s_label = t.sender.display_name if t.sender else (t.source_account.account_number if t.source_account else 'External/Unknown')
        r_label = t.receiver.display_name if t.receiver else (t.destination_account.account_number if t.destination_account else 'External/Unknown')
        G.add_node(s, label=s_label, type='customer' if t.sender_id else 'account', entity_id=t.sender_id)
        G.add_node(r, label=r_label, type='customer' if t.receiver_id else 'account', entity_id=t.receiver_id)
        key = (s,r)
        edge_map[key]['count'] += 1
        edge_map[key]['total'] += float(t.amount)
        edge_map[key]['suspicious'] += 1 if t.is_suspicious else 0
        if len(edge_map[key]['txns']) < 10:
            edge_map[key]['txns'].append({'id':t.id,'transaction_id':t.transaction_id,'amount':str(t.amount),'timestamp':t.timestamp.isoformat(),'suspicious':t.is_suspicious})
    for (s,r), v in edge_map.items():
        G.add_edge(s,r, **v)

    # detect simple cycles
    cycles = []
    try:
        for c in nx.simple_cycles(G):
            if 2 <= len(c) <= 6:
                cycles.append(c)
            if len(cycles) >= 20:
                break
    except Exception:
        cycles = []

    # repeated counterparties / high degree
    suspicious_nodes = []
    for n in G.nodes():
        out_deg = G.out_degree(n)
        in_deg = G.in_degree(n)
        total = out_deg + in_deg
        if total >= 5:
            suspicious_nodes.append({'node':n,'label':G.nodes[n].get('label'),'in_degree':in_deg,'out_degree':out_deg,'reason':'High connection volume'})
    # flag edges with repeated suspicious txns
    suspicious_edges = []
    for s,r,v in G.edges(data=True):
        reasons = []
        if v.get('count',0) >= 3: reasons.append('Repeated counterparties')
        if v.get('suspicious',0) > 0: reasons.append('Contains suspicious transactions')
        if reasons:
            suspicious_edges.append({'source':s,'target':r,'count':v['count'],'total':v['total'],'reasons':reasons})

    nodes = [{'id':n, **G.nodes[n]} for n in G.nodes()]
    edges = [{'source':s,'target':r, **d} for s,r,d in G.edges(data=True)]
    return {
        'nodes': nodes[:max_nodes],
        'edges': [e for e in edges if e['source'] in {n['id'] for n in nodes[:max_nodes]} and e['target'] in {n['id'] for n in nodes[:max_nodes]}],
        'stats': {'node_count': len(nodes), 'edge_count': len(edges), 'cycle_count': len(cycles)},
        'cycles': cycles,
        'suspicious_nodes': suspicious_nodes[:20],
        'suspicious_edges': suspicious_edges[:20],
    }
