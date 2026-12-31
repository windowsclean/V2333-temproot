#!/usr/bin/env python3
"""Offline static validator for the V2333 Sesame draft kernel profile.

Checks schema/ranges, required symbols (including vivo kptr_restrict), symbol
offsets against the kernel's kallsyms, KIMAGE_TEXT_BASE reference encoding, and
raw u32 values in the uncompressed kernel Image.

Inputs are derived from the target's own official stock OTA boot.img (not included
in this repository):
  - Image.decompressed: decompressed kernel Image from boot.img (gzip/lz4/etc.)
  - kallsyms.txt:       extracted kallsyms symbol table ("<hex_addr> <type> <name>")

Usage:
  python3 scripts/validate_sesame_profile_static.py PROFILE.conf \
      --kallsyms /path/to/kallsyms.txt [--image /path/to/Image.decompressed]
"""
import argparse
import json, re, struct, sys, hashlib
from pathlib import Path

KIMAGE_TEXT_BASE = 0xffffffc080000000
KERNEL_TEXT_BASE = 0xffffffc008000000

def parse_conf(text):
    # Minimal HOCON-ish parser for this schema (flat/scoped enough)
    # We'll parse by regex for needed fields.
    out = {}
    def m(pat, cast=str, default=None):
        m=re.search(pat, text, re.S)
        if not m: return default
        v=m.group(1).strip().strip('"')
        return cast(v)
    out['schema_version']=m(r'schema_version\s*=\s*(\d+)', int)
    out['release']=m(r'\nrelease\s*=\s*"([^"]+)"')
    out['kmi']=m(r'\nkmi\s*=\s*"([^"]+)"')
    out['image_base']=m(r'\n\s*image_base\s*=\s*"([^"]+)"')
    out['task_alloc_size']=m(r'task_alloc_size\s*=\s*(\d+)', int)
    out['cred_request']=m(r'cred\s*\{[^}]*request_size\s*=\s*(\d+)', int)
    out['cred_alloc']=m(r'cred\s*\{[^}]*alloc_size\s*=\s*(\d+)', int)
    out['gfp_offset']=m(r'gfp\s*\{[^}]*offset\s*=\s*(\d+)', int)
    out['gfp_size']=m(r'gfp\s*\{[^}]*size\s*=\s*(\d+)', int)
    out['match_bits']=m(r'match_bits\s*=\s*(\d+)', int)
    out['node_offset']=m(r'node_offset\s*=\s*(\d+)', int)
    out['timer_offset']=m(r'timer\s*\{[^}]*offset\s*=\s*"([^"]+)"')
    out['task_alloc_low_bits']=m(r'task_alloc\s*\{[^}]*low_bits\s*=\s*"([^"]+)"')
    out['trigger']=m(r'trigger\s*=\s*"([^"]+)"')
    out['object_size']=m(r'object_size\s*=\s*(\d+)', int)
    out['security_blob']=m(r'security_blob\s*=\s*(\d+)', int)
    out['selinux_blob_off']=m(r'selinux_blob_off\s*=\s*(\d+)', int)
    # symbols
    syms={}
    for name in ['init_groups','init_cred','root_task_group','selinux_state','selinux_blob_sizes','init_user_ns','empty_zero_page','security_hook_heads','init_task','loggers','nf_logger','boot_id','panic_on_warn','root_user','sig_enforce','init_ucounts','kptr_restrict']:
        mm=re.search(rf'\n\s*{re.escape(name)}\s*=\s*(null|"[^"]+")', text)
        if mm:
            v=mm.group(1)
            syms[name]=None if v=='null' else v.strip('"')
    out['symbols']=syms
    # refs image
    refs={}
    for name in ['init_task','init_cred','init_groups']:
        mm=re.search(rf'{name}\s*\{{[^}}]*image\s*=\s*"([^"]+)"', text)
        if mm: refs[name]=mm.group(1)
    out['refs_image']=refs
    bootid=re.search(r'bootid\s*\{[^}]*image\s*=\s*"([^"]+)"', text)
    out['bootid_image']=bootid.group(1) if bootid else None
    return out

def load_kallsyms(path):
    syms={}
    for line in Path(path).read_text().splitlines():
        parts=line.split()
        if len(parts)>=3:
            syms[parts[2]]=int(parts[0],16)
    return syms

def read_u32(path, off):
    b=Path(path).read_bytes()
    return struct.unpack_from('<I', b, off)[0]

def read_u32s(path, off, n):
    b=Path(path).read_bytes()
    return list(struct.unpack_from('<'+'I'*n, b, off))

def main():
    ap = argparse.ArgumentParser(description="Static validator for V2333 Sesame draft kernel profile")
    ap.add_argument("conf", type=Path, help="Path to kernel profile .conf")
    ap.add_argument("--kallsyms", "-k", type=Path, required=True, help="Path to extracted kallsyms.txt")
    ap.add_argument("--image", "-i", type=Path, default=None, help="Path to Image.decompressed (optional; u32 image checks skipped with WARN if omitted)")
    args = ap.parse_args()
    conf_path = args.conf
    ks_path = args.kallsyms
    img_path = args.image
    if not conf_path.is_file():
        ap.error(f"profile not found: {conf_path}")
    if not ks_path.is_file():
        ap.error(f"kallsyms not found: {ks_path}")
    text=conf_path.read_text()
    p=parse_conf(text)
    ks=load_kallsyms(ks_path)
    passes=[]; fails=[]; warns=[]
    def P(name, ok, msg=''):
        (passes if ok else fails).append((name,msg))
        print(('PASS' if ok else 'FAIL')+f' {name}'+(f' :: {msg}' if msg else ''))
    def W(name,msg):
        warns.append((name,msg)); print(f'WARN {name} :: {msg}')

    P('schema_version==4', p['schema_version']==4, p['schema_version'])
    P('release matches target', p['release']=='5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918', p['release'])
    P('image_base expected', p['image_base']=='0xffffffc008000000', p['image_base'])
    # timer ranges (mirror validate.rs intent)
    P('task_alloc_size in 512..16384', 512 <= p['task_alloc_size'] <= 16384, p['task_alloc_size'])
    P('cred.request_size in 16..1024', 16 <= p['cred_request'] <= 1024, p['cred_request'])
    P('cred.alloc_size >= request and <=1024', p['cred_alloc']>=p['cred_request'] and p['cred_alloc']<=1024, (p['cred_request'],p['cred_alloc']))
    P('gfp.offset in 8..64', 8 <= p['gfp_offset'] <= 64, p['gfp_offset'])
    P('gfp.size in {4,8}', p['gfp_size'] in (4,8), p['gfp_size'])
    P('match_bits == 21', p['match_bits']==21, p['match_bits'])
    P('node_offset in 0x40..0x400', 0x40 <= p['node_offset'] <= 0x400, hex(p['node_offset']))
    P('object_size in 16..4096', 16 <= p['object_size'] <= 4096, p['object_size'])
    P('trigger core_state/killable', p['trigger'] in ('core_state','killable'), p['trigger'])
    P('trigger expected core_state', p['trigger']=='core_state', p['trigger'])

    # required symbols present/non-null
    required=['init_groups','init_cred','root_task_group','selinux_state','selinux_blob_sizes','init_user_ns','empty_zero_page','security_hook_heads','init_task','nf_logger','boot_id','panic_on_warn','root_user']
    for sname in required:
        P(f'symbol {sname} present', p['symbols'].get(sname) not in (None,''), p['symbols'].get(sname))
    # vivo guard-neutralising timer requires kptr_restrict
    kpr=p['symbols'].get('kptr_restrict')
    P('symbol kptr_restrict present (vivo guard-neutralising)', kpr not in (None,''), kpr)
    if kpr is not None:
        P('kptr_restrict non-zero', int(kpr,16) != 0, kpr)

    # symbol offsets match kallsyms
    sym_name_map={'nf_logger':'nfulnl_logger','boot_id':'sysctl_bootid'}
    for s,v in p['symbols'].items():
        if v is None: 
            continue
        ks_name=sym_name_map.get(s,s)
        expected=ks.get(ks_name)
        if expected is None:
            W(f'kallsyms missing {ks_name}', 'symbol not found in kallsyms')
            continue
        off = expected - KERNEL_TEXT_BASE
        P(f'symbol {s} offset matches kallsyms', int(v,16) == off, f'profile={v} kallsyms={hex(off)}')

    # refs.image encoding and mapping
    for name, val in p['refs_image'].items():
        n = int(val,16)
        P(f'ref {name}.image uses KIMAGE_TEXT_BASE+offset form', n >= KIMAGE_TEXT_BASE and n < KIMAGE_TEXT_BASE + 0x10000000, val)
        off = n - KIMAGE_TEXT_BASE
        runtime = KERNEL_TEXT_BASE + off
        ks_name=name
        expected=ks.get(ks_name)
        P(f'ref {name}.image resolves to kallsyms VA', expected == runtime, f'profile_off={hex(off)} runtime={hex(runtime)} kallsyms={hex(expected) if expected else None}')
    if p['bootid_image']:
        n=int(p['bootid_image'],16)
        off=n-KIMAGE_TEXT_BASE
        runtime=KERNEL_TEXT_BASE+off
        P('bootid.image resolves to sysctl_bootid', ks.get('sysctl_bootid')==runtime, f'runtime={hex(runtime)} kallsyms={hex(ks.get("sysctl_bootid",0))}')

    # image globals
    if img_path is not None and img_path.is_file():
        P('Image kptr_restrict u32 == 0', read_u32(img_path, int(p['symbols']['kptr_restrict'],16))==0)
        P('Image panic_on_warn u32 == 0', read_u32(img_path, int(p['symbols']['panic_on_warn'],16))==0)
        blobs=read_u32s(img_path, int(p['symbols']['selinux_blob_sizes'],16), 8)
        P('Image selinux_blob_sizes[0] (cred) == 24', blobs[0]==24, blobs)
        P('Image selinux_blob_sizes matches expected [24,16,40,8,4,0,0,0]', blobs==[24,16,40,8,4,0,0,0], blobs)
    else:
        W('image checks skipped', 'pass --image Image.decompressed to enable raw Image u32 checks')

    print(f'SUMMARY PASS={len(passes)} FAIL={len(fails)} WARN={len(warns)}')
    return 1 if fails else 0

if __name__=='__main__':
    sys.exit(main())
