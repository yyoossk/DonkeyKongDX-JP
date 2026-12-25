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

; ---- 4・5. 開始ステージ選択と、壊れた開始番号の直しは kairyou.asm の MoveSel・GetSel に入っている

; ---- 6. 新品のセーブ：初期化のとき記録の検算の値も 0 にする（しないと次の起動でセーブが消える）
SECTION "WipeSite", ROM0[$1FAA]
    call WipeRecord
SECTION "FixBank0", ROM0[$3FE8]
WipeRecord:                     ; a = 0, hl = 消す場所, bc = 長さ
    call $1057
    ld hl, $BE2A                ; 検算の値
    ld [hl+], a
    ld [hl], a
    ld hl, $A4C0                ; 改良機能の記録
    ld c, 7
    jp $1060

; ---- 7. 得点：4,276,800点以上で表示がこわれる／6,553,500点をこえると 0 に戻る
SECTION "Digit10000", ROM0[$202E]
    jr nc, $2037                ; 元は引いた結果の最上位ビットで判定（42768 以上で誤る）
    nop
    nop
SECTION "ScoreSite", ROM0[$0E29]
    call AddScore
    jp $0E3A
SECTION "ScoreSite99", ROMX[$614A], BANK[7]
    ld a, 1
    jp AddScore
SECTION "FixScore", ROM0[$3FB0]
AddScore:                       ; a = 足す点（100点単位）。戻り値 hl = 得点（最大 65535 = 6,553,500点）
    ld hl, $DA41
    add [hl]
    ld [hl+], a
    ld a, [hl]
    adc 0
    ld [hl-], a
    jr nc, .ok
    ld a, $FF
    ld [hl+], a
    ld [hl-], a
.ok
    ld a, [hl+]
    ld h, [hl]
    ld l, a
    ret

; ---- 8. 画面の上に出るとクリアになる（7-12・8-16）
; マリオの当たり判定は Y を8ビットのまま使うので、画面の上に出ると地形の表の 30・31 行目を読む。
; そこ（D76D〜）は地形ではなく集計画面などの作業場所で、残った値が「出口」と同じだとクリアになる。何もない所として扱う
; ---- 9. 5-5 のトゲ抜け：トゲの下の壁（コンベアのすぐ下）の上をしゃがんで通れるので、その壁の当たり判定もトゲにする
SECTION "ProbeEnd", ROMX[$41AA], BANK[8]
    call ProbeFilter            ; 元は ld a,[$DD18]
SECTION "HammerProbe", ROMX[$4998], BANK[8]
    call HammerCell             ; 元は ld a,[de] / bit 5,a
SECTION "FixBank8", ROMX[$7E4D], BANK[8]
ProbeFilter:
    ld hl, $C117                ; 当たった物の記録（7バイト×8。+4,+5 = 地形の番地）
    ld b, 8
.next
    push hl
    ld de, 4
    add hl, de
    ld e, [hl]
    inc hl
    ld d, [hl]
    pop hl
    call OutOfMap
    ld de, 7
    jr c, .in
    ld c, e
    xor a
.clear
    ld [hl+], a
    dec c
    jr nz, .clear
    jr .step
.in
    add hl, de
.step
    dec b
    jr nz, .next
    ld a, [$C829]
    cp 48                       ; 5-5
    jr nz, .done
    ld hl, $C86D + 10 * 128 + 12 * 4
    ld a, [hl+]
    cp $A2                      ; トゲの地形が出ているときだけ
    jr nz, .done
    ld a, [hl]
    dec a
    jr nz, .done
    ld hl, $C86D + 12 * 128 + 12 * 4
    ld a, $A2
    ld [hl+], a
    ld [hl], 1
    ld l, LOW($C86D + 12 * 128 + 13 * 4)
    ld [hl+], a
    ld [hl], 1
.done
    ld a, [$DD18]
    ret
OutOfMap:                       ; de が 30 行目以降なら キャリーなし
    ld a, e
    sub LOW($C86D + 30 * 128)
    ld a, d
    sbc HIGH($C86D + 30 * 128)
    ret
HammerCell:                     ; 地形の外なら Z（何もない）
    call OutOfMap
    jr nc, .none
    ld a, [de]
    bit 5, a
    ret
.none
    xor a
    ret
