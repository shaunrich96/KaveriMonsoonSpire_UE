#!/usr/bin/env python3
"""
Kaveri Pixel Art Sprite Generator
Generates character sprite sheets from the reference palette.
Run from the project root: python3 Art/Kaveri/generate_sprites.py
Outputs PNG files to Art/Kaveri/Sprites/
"""

from PIL import Image, ImageDraw
import os

# Kaveri's color palette (from reference)
PALETTE = {
    # Skin - warm brown (South Indian)
    "skin": (140, 97, 72),           # #8C6148
    "skin_shadow": (107, 71, 46),    # #6B472E
    "skin_highlight": (173, 122, 89), # #AD7A59

    # Hair - vibrant pink
    "hair": (245, 66, 160),          # #F542A0
    "hair_shadow": (184, 46, 115),   # #B82E73
    "hair_highlight": (255, 128, 191), # #FF80BF

    # Clothing - Jasmine-like blue silks with gold
    "silk_blue": (57, 120, 222),     # #3978DE
    "silk_blue_shadow": (30, 71, 148),  # #1E4794
    "silk_blue_highlight": (102, 159, 240), # #669FF0
    "gold": (245, 194, 38),          # #F5C226
    "gold_shadow": (184, 143, 21),   # #B88F15

    # Veena-Blade
    "veena_wood": (153, 90, 38),     # #995A26
    "veena_gold": (230, 191, 51),    # #E6BF33

    # Effects
    "monsoon_blue": (46, 196, 182),  # #2EC4B6
    "monsoon_pink": (245, 106, 189), # #F56ABD

    # Outline
    "outline": (20, 20, 20),
}

# Character dimensions (in pixels)
CHAR_WIDTH = 64
CHAR_HEIGHT = 96
HEAD_HEIGHT = 28
TORSO_HEIGHT = 36
LEG_HEIGHT = 32

# Animation frame counts
IDLE_FRAMES = 8      # More frames for smooth jiggle
SPRINT_FRAMES = 8    # 8-frame run cycle
JUMP_FRAMES = 4      # rise, apex, fall, land
ATTACK_FRAMES = 6
DASH_FRAMES = 4
HURT_FRAMES = 1

import math

def draw_kaveri_base(draw, cx, cy_offset=0, hair_offset=0, cloth_offset=0, bob_offset=0,
                     arm_swing=0, leg_phase=0, is_attacking=False, attack_progress=0):
    """Draw Kaveri with configurable offsets for animation"""
    head_y = 4 + cy_offset
    head_w = 24
    head_h = 20

    # --- HEAD ---
    # Hair (with hair_offset for sway)
    draw.ellipse([cx - 12 + hair_offset, head_y - 4, cx + 12 + hair_offset, head_y + 18], fill=PALETTE["hair"])
    draw.ellipse([cx - 10 + hair_offset, head_y - 2, cx + 10 + hair_offset, head_y + 20], fill=PALETTE["hair_shadow"])
    # Hair highlight strand
    draw.ellipse([cx + 6 + hair_offset, head_y - 2, cx + 12 + hair_offset, head_y + 8], fill=PALETTE["hair_highlight"])

    # Face
    draw.ellipse([cx - 10 + hair_offset, head_y + 2, cx + 10 + hair_offset, head_y + 18], fill=PALETTE["skin"])
    # Hair front bangs
    draw.ellipse([cx - 8 + hair_offset, head_y - 6, cx + 8 + hair_offset, head_y + 2], fill=PALETTE["hair"])
    # Eyes
    draw.ellipse([cx - 6 + hair_offset, head_y + 8, cx - 4 + hair_offset, head_y + 10], fill=PALETTE["outline"])
    draw.ellipse([cx + 4 + hair_offset, head_y + 8, cx + 6 + hair_offset, head_y + 10], fill=PALETTE["outline"])
    # Bindhi
    draw.ellipse([cx - 1 + hair_offset, head_y + 5, cx + 1 + hair_offset, head_y + 7], fill=PALETTE["gold"])

    # --- HAIR flowing back (with sway) ---
    for i in range(5):
        y = head_y + 18 + i * 8 + int(hair_offset * 0.5) + int(cloth_offset * 0.3)
        width = 16 + i + int(abs(hair_offset) * 0.3)
        draw.ellipse([cx - width + hair_offset, y, cx + width + hair_offset, y + 10], fill=PALETTE["hair"])
        draw.ellipse([cx - width + 2 + hair_offset, y + 2, cx + width - 2 + hair_offset, y + 8], fill=PALETTE["hair_shadow"])

    # --- TORSO ---
    torso_y = head_y + 22 + cy_offset
    torso_w = 28
    torso_h = 30

    # Silk top (blue with gold trim)
    draw.rectangle([cx - torso_w//2, torso_y + bob_offset, cx + torso_w//2, torso_y + torso_h + bob_offset], fill=PALETTE["silk_blue"])
    # Gold trim at neck
    draw.rectangle([cx - torso_w//2, torso_y + bob_offset, cx + torso_w//2, torso_y + 3 + bob_offset], fill=PALETTE["gold"])
    # Gold trim at waist
    draw.rectangle([cx - torso_w//2, torso_y + torso_h - 3 + bob_offset, cx + torso_w//2, torso_y + torso_h + bob_offset], fill=PALETTE["gold"])
    # Gold belt
    draw.rectangle([cx - torso_w//2 - 2, torso_y + torso_h - 8 + bob_offset, cx + torso_w//2 + 2, torso_y + torso_h - 5 + bob_offset], fill=PALETTE["gold"])
    # Cloth sway on sides
    draw.rectangle([cx - torso_w//2 - 2 - int(cloth_offset), torso_y + 8 + bob_offset, cx - torso_w//2, torso_y + 20 + bob_offset], fill=PALETTE["silk_blue"])
    draw.rectangle([cx + torso_w//2, torso_y + 8 + bob_offset, cx + torso_w//2 + 2 + int(cloth_offset), torso_y + 20 + bob_offset], fill=PALETTE["silk_blue"])
    draw.rectangle([cx - torso_w//2 - 2 - int(cloth_offset), torso_y + 8 + bob_offset, cx - torso_w//2, torso_y + 20 + bob_offset], fill=PALETTE["silk_blue_shadow"])
    draw.rectangle([cx + torso_w//2, torso_y + 8 + bob_offset, cx + torso_w//2 + 2 + int(cloth_offset), torso_y + 20 + bob_offset], fill=PALETTE["silk_blue_shadow"])

    # Arms
    arm_w = 6
    arm_h = 24
    shoulder_y = torso_y + 4 + bob_offset

    if is_attacking:
        # Attack pose - right arm forward with Veena-Blade
        # Left arm back for balance
        left_arm_x = cx - torso_w//2 - arm_w - arm_swing
        right_arm_x = cx + torso_w//2 + arm_swing
        draw.rectangle([left_arm_x, shoulder_y, left_arm_x + arm_w, shoulder_y + arm_h], fill=PALETTE["skin"])
        draw.rectangle([right_arm_x, shoulder_y, right_arm_x + arm_w, shoulder_y + arm_h], fill=PALETTE["skin"])
        # Veena-Blade in right hand
        if attack_progress > 0:
            blade_cx = right_arm_x + arm_w + 2
            blade_cy = shoulder_y + arm_h // 2
            blade_length = 35
            angle = -0.8 + attack_progress * 2.0
            end_x = blade_cx + int(blade_length * math.cos(angle))
            end_y = blade_cy + int(blade_length * math.sin(angle))
            # Blade trail
            for t in range(4):
                alpha = 180 - t * 40
                trail_x = blade_cx + int((blade_length * t / 4) * math.cos(angle))
                trail_y = shoulder_y + arm_h // 2 + int((blade_length * t / 4) * math.sin(angle))
                trail_img = Image.new("RGBA", (6, 6), (0,0,0,0))
                # Draw trail as line
            draw.line([blade_cx, shoulder_y + arm_h // 2, end_x, end_y], fill=PALETTE["veena_wood"], width=5)
            draw.ellipse([end_x - 5, end_y - 5, end_x + 5, end_y + 5], fill=PALETTE["veena_gold"])
    else:
        # Normal arm positions
        draw.rectangle([cx - torso_w//2 - arm_w, shoulder_y, cx - torso_w//2, shoulder_y + arm_h], fill=PALETTE["skin"])
        draw.rectangle([cx + torso_w//2, shoulder_y, cx + torso_w//2 + arm_w, shoulder_y + arm_h], fill=PALETTE["skin"])

    # --- LEGS ---
    leg_y = torso_y + torso_h + bob_offset
    leg_w = 10
    leg_h = 28

    if leg_phase != 0:
        # Animated legs
        leg_swing = int(8 * math.sin(leg_phase))
        leg_lift = int(4 * abs(math.sin(leg_phase)))

        # Left leg
        left_leg_x = cx - leg_w + leg_swing
        left_leg_y = leg_y - leg_lift
        draw.rectangle([left_leg_x - leg_w//2, leg_y, left_leg_x + leg_w//2, leg_y + leg_h - leg_lift], fill=PALETTE["silk_blue"])
        # Gold trim
        draw.rectangle([left_leg_x - leg_w//2, leg_y + leg_h - 3 - leg_lift, left_leg_x + leg_w//2, leg_y + leg_h - leg_lift], fill=PALETTE["gold"])
        # Foot
        draw.ellipse([left_leg_x - 6, leg_y + leg_h - 4 - leg_lift, left_leg_x + 2, leg_y + leg_h - leg_lift], fill=PALETTE["skin"])

        # Right leg (opposite phase)
        right_leg_x = cx + leg_w - leg_swing
        right_leg_y = leg_y + leg_lift
        draw.rectangle([right_leg_x - leg_w//2, leg_y, right_leg_x + leg_w//2, leg_y + leg_h + leg_lift], fill=PALETTE["silk_blue"])
        draw.rectangle([right_leg_x - leg_w//2, leg_y + leg_h - 3 + leg_lift, right_leg_x + leg_w//2, leg_y + leg_h + leg_lift], fill=PALETTE["gold"])
        draw.ellipse([right_leg_x - 2, leg_y + leg_h - 4 + leg_lift, right_leg_x + 6, leg_y + leg_h + leg_lift], fill=PALETTE["skin"])
    else:
        # Static legs
        draw.rectangle([cx - leg_w, leg_y, cx, leg_y + leg_h], fill=PALETTE["silk_blue"])
        draw.rectangle([cx, leg_y, cx + leg_w, leg_y + leg_h], fill=PALETTE["silk_blue"])
        draw.rectangle([cx - leg_w, leg_y + leg_h - 3, cx, leg_y + leg_h], fill=PALETTE["gold"])
        draw.rectangle([cx, leg_y + leg_h - 3, cx + leg_w, leg_y + leg_h], fill=PALETTE["gold"])
        draw.ellipse([cx - leg_w - 2, leg_y + leg_h - 4, cx + 2, leg_y + leg_h], fill=PALETTE["skin"])
        draw.ellipse([cx - 2, leg_y + leg_h - 4, cx + leg_w + 2, leg_y + leg_h], fill=PALETTE["skin"])

    # --- VEENA-BLADE (on back when not attacking) ---
    if not is_attacking:
        blade_x1 = cx + 18
        blade_y1 = torso_y + 4 + bob_offset
        blade_x2 = cx + 34
        blade_y2 = torso_y + torso_h - 4 + bob_offset
        draw.line([blade_x1, blade_y1, blade_x2, blade_y2], fill=PALETTE["veena_wood"], width=4)
        draw.ellipse([blade_x2 - 4, blade_y2 - 4, blade_x2 + 4, blade_y2 + 4], fill=PALETTE["veena_gold"])

    # --- CLOTH SWAY (silk sash/ribbons) ---
    for i in range(3):
        y = torso_y + 10 + i * 8 + bob_offset
        sway = int(cloth_offset * (0.5 + i * 0.3))
        draw.rectangle([cx - 14, y, cx - 10, y + 6], fill=PALETTE["silk_blue"])
        draw.rectangle([cx + 10, y, cx + 14, y + 6], fill=PALETTE["silk_blue"])
        draw.rectangle([cx - 14 + sway, y + 2, cx - 10 + sway, y + 4], fill=PALETTE["silk_blue_highlight"])
        draw.rectangle([cx + 10 + sway, y + 2, cx + 14 + sway, y + 4], fill=PALETTE["silk_blue_highlight"])

    return

def make_sprite(hair_offset=0, cloth_offset=0, bob_offset=0, arm_swing=0, leg_phase=0, is_attacking=False, attack_progress=0):
    """Create a sprite with configurable animation parameters"""
    img = Image.new("RGBA", (CHAR_WIDTH, CHAR_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = CHAR_WIDTH // 2
    draw_kaveri_base(draw, cx, 0, hair_offset, cloth_offset, bob_offset, arm_swing, leg_phase, is_attacking, 0)
    return img

def make_idle_sheet():
    """Create 8-frame idle animation with jiggle physics: breathing, hair sway, cloth sway, subtle bob"""
    frames = []
    num_frames = 8

    for i in range(num_frames):
        # Breathing cycle
        phase = (i / num_frames) * 2 * math.pi
        breath = (math.sin(phase) + 1) / 2  # 0 to 1
        bob = breath * 1.5  # vertical bob in pixels

        # Hair sway - slower, offset from breathing
        hair_phase = (phase * 0.8) % (2 * math.pi)
        hair_offset = math.sin(hair_phase) * 2.0

        # Cloth sway - even slower, delayed
        cloth_phase = (phase * 0.6 + math.pi * 0.5) % (2 * math.pi)
        cloth_offset = math.sin(cloth_phase) * 1.5

        # Subtle arm swing during breathing
        arm_swing = int(math.sin(phase * 0.5) * 0.5)

        img = make_sprite(
            hair_offset=hair_offset,
            cloth_offset=cloth_offset,
            bob_offset=bob,
            arm_swing=arm_swing
        )
        frames.append(img)

    # Combine vertically
    sheet = Image.new("RGBA", (CHAR_WIDTH, CHAR_HEIGHT * len(frames)), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (0, i * CHAR_HEIGHT))
    return sheet

def make_sprint_sheet(num_frames=8):
    """Create 8-frame sprint/run animation with proper leg/arm cycles"""
    frames = []

    for i in range(num_frames):
        phase = (i / num_frames) * 2 * math.pi

        # Leg cycle - full running motion
        leg_phase = phase
        leg_swing = int(10 * math.sin(leg_phase))
        leg_lift = int(6 * abs(math.sin(leg_phase)))

        # Arm swing - opposite to legs
        arm_swing = int(10 * math.sin(leg_phase + math.pi))

        # Body bob - up/down with each stride
        bob = int(2 * abs(math.sin(leg_phase)))

        # Hair and cloth follow motion with delay
        hair_offset = int(3 * math.sin(leg_phase * 0.5))
        cloth_offset = int(2 * math.sin(leg_phase * 0.5 + math.pi * 0.3))

        img = make_sprite(
            hair_offset=hair_offset,
            cloth_offset=cloth_offset,
            bob_offset=bob,
            arm_swing=arm_swing,
            leg_phase=leg_phase
        )
        frames.append(img)

    # Combine horizontally
    sheet = Image.new("RGBA", (CHAR_WIDTH * len(frames), CHAR_HEIGHT), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * CHAR_WIDTH, 0))
    return sheet

def make_jump_sheet():
    """Create jump frames: rise, apex, fall, land with proper poses"""
    frames = []
    states = ["rise", "apex", "fall", "land"]

    for state in states:
        if state == "rise":
            # Arms up, legs tucked, body extending upward
            img = make_sprite(
                arm_swing=12,  # arms up
                leg_phase=-0.5,  # legs tucked
                bob_offset=2,
                hair_offset=3,
                cloth_offset=2
            )
            # Override legs manually for tucked pose
        elif state == "apex":
            # Arms out, legs slightly bent, floating
            img = make_sprite(
                arm_swing=8,
                leg_phase=0,
                bob_offset=1,
                hair_offset=2,
                cloth_offset=1
            )
        elif state == "fall":
            # Arms down/forward, legs extending
            img = make_sprite(
                arm_swing=-4,
                leg_phase=0.5,
                bob_offset=-1,
                hair_offset=-2,
                cloth_offset=-1
            )
        elif state == "land":
            # Crouched, impact absorbed, arms forward for balance
            img = make_sprite(
                arm_swing=6,
                leg_phase=-0.8,
                bob_offset=-3,
                hair_offset=-3,
                cloth_offset=-2
            )
        frames.append(img)

    # Combine horizontally
    sheet = Image.new("RGBA", (CHAR_WIDTH * len(frames), CHAR_HEIGHT), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * CHAR_WIDTH, 0))
    return sheet

def make_attack_sheet(num_frames=6):
    """Create melee attack animation with Veena-Blade swing"""
    frames = []

    for i in range(num_frames):
        progress = i / (num_frames - 1)
        angle = -0.8 + progress * 2.0  # from behind to front

        img = make_sprite(
            is_attacking=True,
            attack_progress=progress,
            arm_swing=int(15 * progress),
            hair_offset=int(2 * progress),
            cloth_offset=int(2 * progress),
            bob_offset=int(1 * progress)
        )
        frames.append(img)

    sheet = Image.new("RGBA", (CHAR_WIDTH * len(frames), CHAR_HEIGHT), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * CHAR_WIDTH, 0))
    return sheet

def make_dash_sheet():
    """Create dash frames with motion blur"""
    frames = []

    for i in range(4):
        progress = i / 3
        # Increasing speed blur
        blur = int(12 * progress)
        img = make_sprite(
            bob_offset=-2,
            hair_offset=-int(5 * progress),
            cloth_offset=-int(3 * progress)
        )
        draw = ImageDraw.Draw(img)
        # Motion blur silhouettes
        for t in range(3):
            offset = (3 - t) * 8 * progress
            alpha = int(120 * (1 - progress) * (1 - t/3))
            draw.rectangle([16 - offset - blur, 4, 48 - offset + blur, 92],
                          fill=(PALETTE["silk_blue"][0], PALETTE["silk_blue"][1], PALETTE["silk_blue"][2], alpha))
        frames.append(img)

    sheet = Image.new("RGBA", (CHAR_WIDTH * 4, CHAR_HEIGHT), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * CHAR_WIDTH, 0))
    return sheet

def make_turn_sheet(num_frames=6):
    """Create turn animation: character pivots and reorients"""
    frames = []

    for i in range(num_frames):
        progress = i / (num_frames - 1)
        # Turn progress: 0 = facing right, 1 = facing left
        # At 0.5, character is side-on (minimal width)

        # Use different offsets for the turn
        hair_offset = int(2 * math.sin(progress * math.pi))
        cloth_offset = int(3 * math.sin(progress * math.pi))
        bob_offset = int(-2 * math.sin(progress * math.pi))

        img = make_sprite(
            hair_offset=hair_offset,
            cloth_offset=cloth_offset,
            bob_offset=bob_offset,
            arm_swing=0,
            leg_phase=0
        )
        frames.append(img)

    sheet = Image.new("RGBA", (CHAR_WIDTH * len(frames), CHAR_HEIGHT), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * CHAR_WIDTH, 0))
    return sheet

def make_hurt_sheet():
    """Create hurt/knockback frame with flash effect"""
    img = make_sprite(
        arm_swing=-8,
        leg_phase=-0.5,
        bob_offset=-4,
        hair_offset=-4,
        cloth_offset=-3
    )
    draw = ImageDraw.Draw(img)
    # Red flash overlay
    overlay = Image.new("RGBA", img.size, (255, 50, 50, 120))
    img = Image.alpha_composite(img, overlay)
    return img

def main():
    output_dir = "Art/Kaveri/Sprites"
    os.makedirs(output_dir, exist_ok=True)

    print("Generating Kaveri sprite sheets...")

    # Idle with jiggle physics
    idle = make_idle_sheet()
    idle.save(os.path.join(output_dir, "Kaveri_Idle.png"))
    print("  Generated Idle (8 frames vertical) - breathing, hair sway, cloth sway, bob")

    # Sprint
    sprint = make_sprint_sheet(8)
    sprint.save(os.path.join(output_dir, "Kaveri_Sprint.png"))
    print("  Generated Sprint (8 frames horizontal) - full leg/arm cycles, body bob")

    # Jump
    jump = make_jump_sheet()
    jump.save(os.path.join(output_dir, "Kaveri_Jump.png"))
    print("  Generated Jump (4 frames horizontal) - rise, apex, fall, land")

    # Turn
    turn = make_turn_sheet(6)
    turn.save(os.path.join(output_dir, "Kaveri_Turn.png"))
    print("  Generated Turn (6 frames horizontal) - pivot with hair/cloth sway")

    # Attack
    attack = make_attack_sheet(6)
    attack.save(os.path.join(output_dir, "Kaveri_Attack.png"))
    print("  Generated Attack (6 frames horizontal) - Veena-Blade swing")

    # Hurt
    hurt = make_hurt_sheet()
    hurt.save(os.path.join(output_dir, "Kaveri_Hurt.png"))
    print("  Generated Hurt")

    # Dash
    dash = make_dash_sheet()
    dash.save(os.path.join(output_dir, "Kaveri_Dash.png"))
    print("  Generated Dash (4 frames horizontal) - motion blur")

    # Also save palette reference
    palette_img = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(palette_img)
    x = 0
    for name, color in PALETTE.items():
        draw.rectangle([x, 0, x + 32, 32], fill=color)
        draw.text((x, 34), name, fill=(255, 255, 255, 255))
        x += 32
    palette_img.save(os.path.join(output_dir, "Kaveri_Palette.png"))
    print("  Generated Palette reference")

    print(f"\nAll sprites saved to {output_dir}/")
    print("Import these into Unreal as Paper2D Sprites:")
    print("  - Set Pixels Per Unit: 16")
    print("  - Filter Mode: Point (no filter)")
    print("  - Generate Mip Maps: Off")
    print("  - Create Flipbooks from the frame sheets")

if __name__ == "__main__":
    main()
