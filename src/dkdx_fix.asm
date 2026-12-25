; ドンキーコングDX 元ロムのバグ修正（DX適用済みROM = 後期版ベース の上に重ねる）
; rgblink -O でDXのROMに上書きする

; ---- 1. 無限落下：落下の段階 $DD1F が 3（落下死）を超えて表の外を読むのを防ぐ
SECTION "FallCapSite", ROMX[$4403], BANK[7]
    jp FallCap
    nop
; ---- 2. バック宙中のつかみ：物をつかんだら「バック宙中」($FF92 bit5) を消す
SECTION "GrabSite", ROMX[$4B37], BANK[7]
    call GrabClear
    nop
    nop
; ---- 3. 連続ジャンプ：足場から落ちている間 ($DD1A=3) は次のジャンプを受けつけない
SECTION "Handspring1", ROMX[$5F7C], BANK[7]
    call JumpNotFalling
SECTION "Handspring2", ROMX[$602D], BANK[7]
    call JumpNotFalling

SECTION "FixBank7", ROMX[$7F90], BANK[7]
FallCap:
    ld a, [$DD1F]
    cp 3
    jp nc, $449E
    ld c, a
    jp $4407
GrabClear:
    ld a, [hl]
    and $DF
    or $C8
    ld [hl], a
    xor a
    ret
JumpNotFalling:         ; 戻り値: carry=1 ならジャンプ
    ld a, [$DD1A]
    cp 3
    jr z, .no
    ldh a, [$FF8B]
    rra
    ret
.no
    and a
    ret
FixBank7End:

; ---- 4. 開始ステージ選択（上）：到達済みか確かめてから1回だけ保存する
SECTION "CheckpointUp", ROMX[$5598], BANK[1]
    ld c, a
    pop af
    cp c
    jr nc, CheckpointOk
    ld c, 0
CheckpointOk:
    ld a, c
    ld [hl+], a
    swap a
    ld [hl], a
    nop
    nop
    ASSERT @ == $55A6
; ---- 開始ステージ選択（下）：途中で電源が切れても番号が増えない順で保存する
SECTION "CheckpointDown", ROMX[$5680], BANK[1]
    jp StoreDown
; ---- 5. 壊れた開始番号（25以上）は最初のステージとして扱う
SECTION "CheckpointLoad", ROMX[$4D52], BANK[1]
    call ClampCheckpoint
    nop

SECTION "FixBank1", ROMX[$7BB0], BANK[1]
StoreDown:
    inc hl
    swap a
    ld [hl-], a
    swap a
    ld [hl], a
    ret
ClampCheckpoint:
    or b
    cp 25
    jr c, .ok
    xor a
.ok
    ld e, a
    ld d, 0
    ret
