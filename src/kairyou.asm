; ドンキーコングDX 改良機能（残り人数・やり直し・1面ごとの選択・早送り）

DEF SAVE_STAGE EQU $A4C0        ; ファイルごとに2バイト：選んだステージ, 到達したステージ（空き領域）
DEF SAVE_LIVES EQU $A4C6        ; $A5 なら残り人数が減らない
DEF LIVES_ON   EQU $A5
DEF NUMBUF     EQU $C880        ; セーブ選択画面の番号の絵（6バイト）
DEF BANK_K     EQU $38
DEF TILE1      EQU $67          ; ポーズ画面で使う絵の番号（VRAMバンク1の空き）

MACRO FARK
    ldh a, [$FF8C]
    push af
    ld a, BANK_K
    rst $10
    call \1
    pop af
    rst $10
ENDM

MACRO FARK_CARRY                ; carry を返す呼び出し
    ldh a, [$FF8C]
    push af
    ld a, BANK_K
    rst $10
    call \1
    pop bc
    ld a, b
    rst $10                     ; rst $10 は carry を変えない
ENDM

; ================ 書きかえる場所（バンク0・1）
SECTION "LoopSite", ROM0[$017E]
    call FastForward
    nop
    nop
SECTION "LoseLifeSite", ROM0[$0958]
    call LoseLife
    nop
SECTION "StageSite", ROM0[$0D1B]
    call StageStart
SECTION "PauseInitSite", ROM0[$3544]
    call PauseInit
    nop
SECTION "PauseStepSite", ROMX[$4D66], BANK[1]
    jp PauseStep
SECTION "StartIndexSite", ROMX[$4D52], BANK[1]
    call SetStart
    jp $4D63
SECTION "EraseSite", ROMX[$54C9], BANK[1]
    call EraseFile
SECTION "UpSite", ROMX[$5558], BANK[1]
    ld c, 0
    jp MoveStage
SECTION "DownSite", ROMX[$5619], BANK[1]
    ld c, 1
    jp MoveStage
SECTION "ShowNumSite", ROMX[$55FF], BANK[1]
    pop af
    call ShowNum
    jp $560F
SECTION "DrawNumSite", ROMX[$586D], BANK[1]
    jp DrawNum
SECTION "FileInitSite", ROMX[$577F], BANK[1]
    call FileInit

; ================ バンク0
SECTION "Kairyou0", ROM0[$3E92]
; ---- 早送り：B を押している間、演出の処理を1画面で3回進める
FastForward:
    ld hl, $C72F
    res 0, [hl]
    ld b, 2
.loop
    ldh a, [$FF8A]
    bit 1, a
    ret z
    ld hl, $C72E                ; 画面へ書く予定が残っていたら待つ
    ld a, [hl+]
    inc hl
    cp [hl]
    ret nz
    push bc
    FARK_CARRY CanSkip
    pop bc
    ret nc
    push bc
    ld hl, $FF95
    inc [hl]
    call $1022
    call $01EC
    call $01A9
    ld hl, $C72F
    res 0, [hl]
    pop bc
    dec b
    jr nz, .loop
    ret

; セーブ領域を開く／元の状態に戻す（a はこわれる）
MACRO SRAM_OPEN
    ld a, [$C86A]
    push af
    call $1EC0
ENDM
MACRO SRAM_BACK
    pop af
    ld [$C86A], a
    ld [$0000], a
ENDM

; ---- 残り人数
LoseLife:                       ; 戻り値 hl = 残り人数の場所
    SRAM_OPEN
    ld a, [SAVE_LIVES]
    ld b, a
    SRAM_BACK
    ld hl, $DA43
    ld a, b
    cp LIVES_ON
    ret z
    dec [hl]
    ret

StageStart:                     ; a = ステージ番号
    ld [$C829], a
    push af
    push bc
    push de
    push hl
    FARK RecordStage
    pop hl
    pop de
    pop bc
    pop af
    ret

PauseInit:
    FARK DrawPause
    xor a
    ld [$C809], a
    ret

SetStart:                       ; b | a = 選んだ区切り
    or b
    ld b, a
    FARK StartStage
    ret
EraseFile:
    call $1EC0
    FARK EraseStage
    ret
ShowNum:                        ; hl を保つ。de = 番号の絵
    push hl
    SRAM_OPEN
    ld a, [$CE20]
    ld c, a
    FARK BuildNum
    SRAM_BACK
    pop hl
    ld de, NUMBUF
    ret
DrawNum:                        ; hl = 書く場所, de = セーブの中（区切りの次）。セーブは開いている
    push de
    push hl
    push bc
    ld a, e
    rrca
    rrca
    rrca
    and 3
    ld c, a
    push hl
    FARK BuildNum
    pop hl
    ld de, NUMBUF
    ld bc, $001E
    call .row
    add hl, bc
    call .row
    pop bc
    pop hl
    pop de
    ret
.row
    ld a, [de]
    inc de
    ld [hl+], a
    ld a, [de]
    inc de
    ld [hl+], a
    ld a, [de]
    inc de
    ld [hl], a
    ret
FileInit:
    call $20C9
    FARK MakeNarrow
    ret
CallMoveSel:
    FARK_CARRY MoveSel
    ret
CallToggleLives:
    FARK ToggleLives
    ret
TextON:  db TILE1 + 17, TILE1 + 18, TILE1 + 19
TextOFF: db TILE1 + 12, TILE1 + 14, TILE1 + 14

; ================ バンク1
SECTION "Kairyou1", ROMX[$7BB0], BANK[1]
; ---- セーブ選択：1面ずつ動かす。c = 0 上 / 1 下
MoveStage:
    call $1EC0
    call CallMoveSel
    jr nc, .none
    xor a
    ld [$C20B], a
    call $1D2A
    jp $1EC9
.none
    ld a, 1
    ldh [$FF90], a
    jp $1EC9

; ---- ポーズ画面（CONTINUE / RETRY / SAVE+END / RECORD）
PauseStep:
    call $10DD
    ld hl, $C809
    ldh a, [$FF8B]
    ld b, a
    bit 2, b
    jr nz, .lives
    and $C0
    jr z, .button
    bit 6, b
    ld a, [hl]
    jr z, .down
    dec a
    jr .move
.down
    inc a
.move
    and 3
    ld [hl], a
    swap a
    add $58
    ld [$C203], a
.sound
    ld a, 6
    ld [$C82E], a
    ld [$C835], a
    ret
.lives
    call CallToggleLives
    jr .sound
.button
    ld a, b
    and 9
    ret z
    ld a, $30
    ld [$C82D], a
    ld [$C835], a
    ld a, [hl]
    or a
    jp z, $4DA9                 ; つづける
    dec a
    jr z, .retry
    dec a
    jp z, $4DB4                 ; セーブして終わる
    jp $4DC9                    ; 記録
.retry                          ; ミスしたときと同じ手順で、残り人数を減らさずに始める
    ld hl, $C82B
    set 3, [hl]
    set 4, [hl]
    call .back
    jr z, .found
    call .back
    jr z, .found
    call $0DBA
    call $0DBA
.found
    ld hl, $C858
    ld a, $FF
    ld [hl+], a
    xor a
    ld [hl], a
    ld [$C838], a
    ldh [$FF90], a
    ld a, $80
    ld [$C836], a
    ld a, $10
    ldh [$FF8E], a
    ret
.back                           ; 台本を1つ戻す。面の始まりなら z
    call $0DC7
    call $0DDA
    ld a, c
    cp 2
    ret z
    cp $15
    ret

; ================ バンク38h
SECTION "KairyouK", ROMX[$4000], BANK[BANK_K]
CanSkip:                        ; 早送りしてよい場面なら carry
    ld hl, .list
    ldh a, [$FF8E]
    ld d, a
    ldh a, [$FF90]
    ld e, a
    ld a, d
    cp 30
    jr nz, .next
    ld a, [$C82B]               ; 放っておいたときの見本プレイは対象外
    bit 5, a
    jr nz, .no
.next
    ld a, [hl+]
    or a
    jr z, .no
    cp d
    ld a, [hl+]
    jr nz, .next
    cp e
    jr nz, .next
    scf
    ret
.no
    and a
    ret
.list                           ; 場面, 段階（絵を順に読みこんでいる段階は入れない）
    db 4,1, 4,2
    db 16,$02, 16,$0C, 16,$0D, 16,$17, 16,$18, 16,$19, 16,$1A, 16,$1C, 16,$1F, 16,$25
    db 16,$2A, 16,$2B, 16,$2C
    db 20,$12, 20,$13, 20,$14, 20,$15, 20,$16, 20,$17, 20,$18, 20,$19, 20,$1A
    db 30,1, 30,3, 30,4, 30,5, 30,6
    db 0

StageAddr:                      ; a = ステージ -> hl = 表
    push de
    ld l, a
    ld h, 0
    ld d, h
    ld e, l
    add hl, hl
    add hl, hl
    add hl, de
    ld de, StageTable
    add hl, de
    pop de
    ret
GroupOf:                        ; a = ステージ -> a = 区切り（101以上は $FF）
    cp 101
    ld a, $FF
    ret nc
    ld a, b
    push hl
    call StageAddr
    inc hl
    inc hl
    ld a, [hl]
    pop hl
    ret
FirstOf:                        ; a = 区切り -> a = 最初のステージ
    cp 25
    jr c, .ok
    xor a
.ok
    push hl
    push de
    ld e, a
    ld d, 0
    ld hl, FirstStage
    add hl, de
    ld a, [hl]
    pop de
    pop hl
    ret
FileAddr:                       ; c = ファイル -> hl = $BFC0 + 8c
    ld a, c
    add a
    add a
    add a
    add $C0
    ld l, a
    ld h, $BF
    ret
Nibbles:                        ; hl -> a（4ビットずつの2バイト）。25以上は 0
    ld a, [hl+]
    and $0F
    ld b, a
    ld a, [hl+]
    and $0F
    swap a
    or b
    cp 25
    ret c
    xor a
    ret
RecAddr:                        ; c = ファイル -> hl = SAVE_STAGE + 2c
    ld a, c
    add a
    add LOW(SAVE_STAGE)
    ld l, a
    ld h, HIGH(SAVE_STAGE)
    ret

; c = ファイル -> d = 選んだステージ, e = 選べる最後のステージ
GetSel:
    call FileAddr
    inc hl
    inc hl
    call Nibbles
    push af                     ; 選んだ区切り
    call Nibbles
    ld d, a                     ; 到達した区切り
    call FirstOf
    ld e, a
    call RecAddr
    inc hl
    ld b, [hl]
    ld a, b
    call GroupOf
    cp d
    jr nz, .max
    ld e, b
.max
    pop af
    ld d, a
    dec hl
    ld b, [hl]
    ld a, b
    call GroupOf
    cp d
    jr nz, .first
    ld a, e
    cp b
    jr c, .first
    ld d, b
    ret
.first
    ld a, d
    call FirstOf
    ld d, a
    ret

MoveSel:                        ; c = 0 上 / 1 下。動いたら carry
    ld a, c
    ldh [$FF8D], a
    ld a, [$CE20]
    cp 3
    jr nc, .no
    ld c, a
    ld b, a
    inc b
    ld a, $80
.bit
    rlca
    dec b
    jr nz, .bit
    ld b, a
    ld a, [$BFBF]
    and b
    ret z                       ; 使っていないファイル
    call GetSel
    ld a, e
    or a
    ret z
    ldh a, [$FF8A]
    and 4
    ld b, a                     ; SELECT を押していれば区切りごと
    ldh a, [$FF8D]
    or a
    jr nz, .down
    ld a, b
    or a
    jr nz, .upgroup
    ld a, d
    inc a
    cp e
    jr z, .set
    jr c, .set
    xor a
    jr .set
.upgroup
    ld b, d
    ld a, b
    call GroupOf
    inc a
    cp 25
    jr nc, .zero
    call FirstOf
    cp e
    jr z, .set
    jr c, .set
.zero
    xor a
    jr .set
.down
    ld a, d
    or a
    jr z, .last
    ld a, b
    or a
    jr nz, .downgroup
    ld a, d
    dec a
    jr .set
.last
    ld a, e
    jr .set
.downgroup
    ld b, d
    ld a, b
    call GroupOf
    ld b, a
    call FirstOf
    cp d
    jr nz, .set                 ; 区切りの途中なら、その最初へ
    ld a, b
    dec a
    call FirstOf
.set
    ld d, a
    call RecAddr
    ld [hl], d
    ld b, d
    ld a, b
    call GroupOf
    ld d, a
    call FileAddr
    inc hl
    inc hl
    ld a, d
    ld [hl+], a
    swap a
    ld [hl], a
    scf
    ret
.no
    and a
    ret

StartStage:                     ; b = 選んだ区切り（セーブは開いている）
    ld a, [$BFBE]
    and 3
    ld c, a
    call GetSel
    ld a, d
    call StageAddr
    inc hl
    inc hl
    inc hl
    ld a, [hl+]
    ld [$C85C], a
    ld a, [hl]
    ld [$C85D], a
    ret

RecordStage:                    ; 始めたステージを記録する
    ld a, [$C82B]
    bit 5, a
    ret nz                      ; 見本プレイ
    ld a, [$C829]
    cp 101
    ret nc
    ld d, a
    ld a, [$C86A]
    push af
    call $1EC0
    ld a, [$BFBE]
    and 3
    cp 3
    jr z, .end
    ld c, a
    call RecAddr
    ld a, d
    ld [hl+], a
    ld a, [hl]
    cp 101
    jr nc, .new
    cp d
    jr nc, .end
.new
    ld [hl], d
.end
    pop af
    ld [$C86A], a
    ld [$0000], a
    ret
EraseStage:
    ld a, [$CE20]
    and 3
    ld c, a
    call RecAddr
    xor a
    ld [hl+], a
    ld [hl], a
    ret

BuildNum:                       ; c = ファイル -> NUMBUF に「ワールド-面」の絵
    call GetSel
    ld a, d
    call StageAddr
    ld a, [hl+]
    add a
    add $30
    ld [NUMBUF], a
    inc a
    ld [NUMBUF + 3], a
    ld a, [hl]
    ld b, $54
    cp 10
    jr c, .one
    ld b, $56                   ; 「-1」と細い数字
    add ($60 - $30) / 2 - 10
.one
    add a
    add $30
    ld [NUMBUF + 2], a
    inc a
    ld [NUMBUF + 5], a
    ld a, b
    ld [NUMBUF + 1], a
    inc a
    ld [NUMBUF + 4], a
    ret

MakeNarrow:                     ; 10〜16面の2けた目の絵を、画面にある数字から作る（画面は消えている）
    ld de, $9300                ; ふつうの数字 0
    ld hl, $9600
    ld b, 7
.digit
    push bc
    ld bc, $94A0                ; 細い 3（左端の影だけ使う）
.byte
    ld a, [bc]
    inc bc
    and $80
    push bc
    ld b, a
    ld a, [de]
    inc de
    and $7F
    or b
    pop bc
    ld [hl+], a
    ld a, l
    and $1F
    jr nz, .byte
    pop bc
    dec b
    jr nz, .digit
    ret

DrawPause:                      ; ポーズ画面のメニューを書き直す（画面は消えている）
    ld a, $58
    ld [$C203], a
    ld a, 1
    ldh [$FF4F], a
    ld hl, PauseTiles
    ld de, $9000 + TILE1 * 16
    ld bc, PauseTilesEnd - PauseTiles
    call $1065
    ld hl, PauseAttr
    call .map
    xor a
    ldh [$FF4F], a
    ld hl, PauseMap
    call .map
    call LivesText
    ld de, $9C00 + 17 * 32 + 16
    ld c, 3
.on
    ld a, [hl+]
    ld [de], a
    inc de
    dec c
    jr nz, .on
    ret
.map
    ld de, $9C00 + 9 * 32
    ld b, 9
.row
    ld c, 20
.col
    ld a, [hl+]
    ld [de], a
    inc de
    dec c
    jr nz, .col
    ld a, e
    add 12
    ld e, a
    jr nc, .nc
    inc d
.nc
    dec b
    jr nz, .row
    ret
LivesText:                      ; hl = ON / OFF の絵の並び
    ld a, [$C86A]
    push af
    call $1EC0
    ld a, [SAVE_LIVES]
    ld b, a
    pop af
    ld [$C86A], a
    ld [$0000], a
    ld a, b
    cp LIVES_ON
    ld hl, TextON
    ret z
    ld hl, TextOFF
    ret
ToggleLives:
    call $1EC0
    ld hl, SAVE_LIVES
    ld a, [hl]
    cp LIVES_ON
    ld a, 0
    jr z, .set
    ld a, LIVES_ON
.set
    ld [hl], a
    call $1EC9
    call LivesText
    push hl
    call $164C                  ; 画面へ書く予定に入れる
    pop de
    ld a, LOW($9C00 + 17 * 32 + 16)
    ld [hl+], a
    ld a, HIGH($9C00 + 17 * 32 + 16)
    ld [hl+], a
    ld a, 1
    ld [hl+], a
    ld a, 3
    ld [hl+], a
    ld a, e
    ld [hl+], a
    ld [hl], d
    ret

INCLUDE "build/stages.inc"
INCLUDE "build/pause.inc"
