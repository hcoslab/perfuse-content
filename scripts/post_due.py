"""Posts queued items whose time has come. Runs on GitHub Actions.
queue/queue.json: [{"id","channel","scheduled_at"(KST, 'YYYY-MM-DD HH:MM'),"text","video","title","status"}]
status: ready -> posted | error | missed
"""
import json, os, sys, time, urllib.parse, urllib.request, datetime

KST = datetime.timezone(datetime.timedelta(hours=9))
Q = 'queue/queue.json'
MAX_PER_RUN = 3          # never burst more than this in one run
LATE_LIMIT_H = 6         # if a run was missed by more than this, mark 'missed' instead of posting late

def api(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, data=body, method='POST' if body else 'GET'), timeout=60) as r:
        return json.loads(r.read())

def post_threads(item):
    tok = os.environ['THREADS_TOKEN']
    base = 'https://graph.threads.net/v1.0/me'
    c = api(f'{base}/threads', {'media_type': 'TEXT', 'text': item['text'], 'access_token': tok})
    time.sleep(5)
    p = api(f'{base}/threads_publish', {'creation_id': c['id'], 'access_token': tok})
    return p['id']

POSTERS = {'threads': (post_threads, 'THREADS_TOKEN')}

def main():
    q = json.load(open(Q, encoding='utf-8'))
    now = datetime.datetime.now(KST)
    done = 0
    for it in q:
        if it.get('status') != 'ready' or done >= MAX_PER_RUN:
            continue
        when = datetime.datetime.strptime(it['scheduled_at'], '%Y-%m-%d %H:%M').replace(tzinfo=KST)
        if when > now:
            continue
        poster = POSTERS.get(it['channel'])
        if not poster or not os.environ.get(poster[1]):
            print(f"skip {it['id']}: {it['channel']} not connected yet")
            continue
        if now - when > datetime.timedelta(hours=LATE_LIMIT_H):
            it['status'] = 'missed'; print(f"missed {it['id']}"); continue
        try:
            it['post_id'] = poster[0](it)
            it['status'] = 'posted'
            it['posted_at'] = now.strftime('%Y-%m-%d %H:%M')
            print(f"posted {it['id']} -> {it['post_id']}")
        except Exception as e:
            msg = getattr(e, 'read', lambda: b'')().decode(errors='ignore') or str(e)
            it['status'] = 'error'; it['error'] = msg[:300]
            print(f"error {it['id']}: {msg[:300]}")
        done += 1
    json.dump(q, open(Q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def check():
    tok = os.environ.get('THREADS_TOKEN')
    if not tok:
        print('THREADS_TOKEN: not set'); return
    try:
        me = api('https://graph.threads.net/v1.0/me?fields=id,username&access_token=' + urllib.parse.quote(tok))
        print('THREADS_TOKEN: OK, account =', me.get('username'))
    except Exception as e:
        msg = getattr(e, 'read', lambda: b'')().decode(errors='ignore') or str(e)
        print('THREADS_TOKEN: FAILED', msg[:300])

if __name__ == '__main__':
    check() if (sys.argv[1:] == ['check']) else main()
