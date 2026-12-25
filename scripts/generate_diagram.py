#!/usr/bin/env python3
"""Generate AI Agent Architecture flow diagram as PNG and SVG images."""

from PIL import Image, ImageDraw, ImageFont
import os

# --- Configuration ---
WIDTH = 2400
HEIGHT = 2000
BG_COLOR = "#0d1117"
CARD_RADIUS = 18

# Color palette
COLORS = {
    "safety": "#e94560",
    "memory": "#0f3460",
    "observe_layer": "#7c3aed",
    "step": "#1e3a5f",
    "step_border": "#2e86c1",
    "decision": "#e94560",
    "start": "#27ae60",
    "end": "#e74c3c",
    "arrow": "#8b95a5",
    "text": "#ffffff",
    "text_dim": "#a0aab4",
    "subtext": "#c0c8d0",
    "layer_bg": "#161b22",
    "layer_border": "#30363d",
    "loop_arrow": "#f39c12",
    "header_bg": "#1a2332",
}


def hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def try_load_font(size):
    """Try to load a good font, fall back gracefully."""
    font_paths = [
        "/System/Library/Fonts/SFPro-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSText-Bold.otf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except (OSError, Exception):
                continue
    return ImageFont.load_default()


def try_load_font_regular(size):
    font_paths = [
        "/System/Library/Fonts/SFPro-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSText.otf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except (OSError, Exception):
                continue
    return ImageFont.load_default()


def draw_rounded_rect(draw, xy, fill, outline=None, radius=18, outline_width=2):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=outline_width)


def draw_arrow(draw, start, end, color, width=3, head_size=12):
    draw.line([start, end], fill=color, width=width)
    # Arrowhead
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = (dx**2 + dy**2) ** 0.5
    if length == 0:
        return
    udx, udy = dx / length, dy / length
    # Arrow head points
    px = end[0] - udx * head_size
    py = end[1] - udy * head_size
    # Perpendicular
    perp_x, perp_y = -udy * head_size * 0.5, udx * head_size * 0.5
    points = [end, (px + perp_x, py + perp_y), (px - perp_x, py - perp_y)]
    draw.polygon(points, fill=color)


def draw_curved_arrow_down_left(draw, start, end, color, width=3):
    """Draw an L-shaped arrow going down then left."""
    mid_y = end[1]
    # Vertical segment
    draw.line([start, (start[0], mid_y)], fill=color, width=width)
    # Horizontal segment
    draw.line([(start[0], mid_y), end], fill=color, width=width)
    # Arrowhead
    head_size = 12
    points = [
        end,
        (end[0] + head_size, end[1] - head_size * 0.5),
        (end[0] + head_size, end[1] + head_size * 0.5),
    ]
    draw.polygon(points, fill=color)


def text_center(draw, xy, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = xy[0] - tw // 2
    y = xy[1] - th // 2
    draw.text((x, y), text, font=font, fill=fill)


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), hex_to_rgb(BG_COLOR))
    draw = ImageDraw.Draw(img)

    # Fonts
    font_title = try_load_font(52)
    font_subtitle = try_load_font_regular(26)
    font_heading = try_load_font(30)
    font_body = try_load_font_regular(22)
    font_small = try_load_font_regular(19)
    font_emoji = try_load_font(28)
    font_label = try_load_font(24)
    font_loop = try_load_font(22)

    # --- Title ---
    text_center(draw, (WIDTH // 2, 55), "AI Agent Architecture", font_title, hex_to_rgb(COLORS["text"]))
    text_center(
        draw,
        (WIDTH // 2, 100),
        "A loop, not a pipeline  —  Perceive → Reason → Plan → Act → Observe → Respond",
        font_subtitle,
        hex_to_rgb(COLORS["text_dim"]),
    )

    # === CROSS-CUTTING LAYERS (top banner) ===
    layer_y = 135
    layer_h = 160
    draw_rounded_rect(
        draw,
        (60, layer_y, WIDTH - 60, layer_y + layer_h),
        fill=hex_to_rgb(COLORS["layer_bg"]),
        outline=hex_to_rgb(COLORS["layer_border"]),
        radius=16,
        outline_width=2,
    )
    text_center(
        draw,
        (WIDTH // 2, layer_y + 25),
        "CROSS-CUTTING LAYERS  (always active across every cycle)",
        font_heading,
        hex_to_rgb(COLORS["text_dim"]),
    )

    # Three layer cards
    layer_cards = [
        ("🛡️  Safety & Guardrails", COLORS["safety"], "Auth • Input/Output filtering • Rate limits • Human gates • Grounding"),
        ("🧠  Memory System", COLORS["memory"], "Working memory • Short-term • Long-term (vector/DB) • Episodic"),
        ("📊  Observability & Control", COLORS["observe_layer"], "Tracing • Metrics • Error detection • Alerting • Kill switch • Audit"),
    ]
    card_w = 700
    card_h = 75
    card_gap = 30
    total_w = card_w * 3 + card_gap * 2
    start_x = (WIDTH - total_w) // 2
    card_y = layer_y + 55

    for i, (title, color, desc) in enumerate(layer_cards):
        cx = start_x + i * (card_w + card_gap)
        draw_rounded_rect(
            draw,
            (cx, card_y, cx + card_w, card_y + card_h),
            fill=hex_to_rgb(color),
            radius=12,
        )
        text_center(draw, (cx + card_w // 2, card_y + 22), title, font_label, hex_to_rgb(COLORS["text"]))
        text_center(draw, (cx + card_w // 2, card_y + 52), desc, font_small, hex_to_rgb("#dde0e3"))

    # === MAIN LOOP STEPS ===
    # Layout: two rows of 3 steps, connected in a flow
    step_w = 580
    step_h = 240
    step_gap_x = 80
    step_gap_y = 100

    steps_row1_y = layer_y + layer_h + 60
    steps_row2_y = steps_row1_y + step_h + step_gap_y

    total_steps_w = step_w * 3 + step_gap_x * 2
    steps_start_x = (WIDTH - total_steps_w) // 2

    steps = [
        {
            "title": "1. PERCEIVE",
            "icon": "📥",
            "subtitle": "Turn raw input into meaning",
            "items": [
                "Receive input (text, voice, API, event)",
                "Parse & normalize to structured format",
                "Detect intent — what user wants",
                "Extract entities & constraints",
                "Retrieve relevant memory context",
            ],
        },
        {
            "title": "2. REASON",
            "icon": "⚙️",
            "subtitle": "The brain — decide what to do",
            "items": [
                "Evaluate request against context",
                "Simple? → respond directly (skip to 6)",
                "Complex? → move to planning",
                "Apply: CoT, ReAct, Tree of Thought",
                "Generate intermediate reasoning",
            ],
        },
        {
            "title": "3. PLAN",
            "icon": "📋",
            "subtitle": "Break complex goals into steps",
            "items": [
                "Decompose task into subtasks",
                "Define dependencies & order",
                "Select tools & agents per subtask",
                "Estimate feasibility, flag risks",
                "Delegate to sub-agents if needed",
            ],
        },
        {
            "title": "4. ACT",
            "icon": "🔧",
            "subtitle": "Do real work in the world",
            "items": [
                "Call tools — APIs, DBs, code exec",
                "Connect via MCP, function calling",
                "Delegate to specialized sub-agents",
                "Handle errors: retry → fallback → escalate",
                "Record results into memory",
            ],
        },
        {
            "title": "5. OBSERVE",
            "icon": "🔍",
            "subtitle": "Close the feedback loop",
            "items": [
                "Evaluate: did the action succeed?",
                "Check against original goal",
                "Goal met → move to Respond",
                "Not met → loop back to Reason",
                "Stuck → change strategy or ask user",
            ],
        },
        {
            "title": "6. RESPOND",
            "icon": "📤",
            "subtitle": "Deliver the final result",
            "items": [
                "Format output for user & channel",
                "Summarize actions taken",
                "Run final output safety checks",
                "Update long-term memory",
                "Deliver response",
            ],
        },
    ]

    step_positions = []
    for i, step in enumerate(steps):
        row = i // 3
        col = i % 3
        # Row 2 is reversed order (right to left) for a U-shaped flow
        if row == 1:
            col = 2 - col
        x = steps_start_x + col * (step_w + step_gap_x)
        y = steps_row1_y + row * (step_h + step_gap_y)
        step_positions.append((x, y, step))

    # Draw step cards
    for x, y, step in step_positions:
        # Card background
        draw_rounded_rect(
            draw,
            (x, y, x + step_w, y + step_h),
            fill=hex_to_rgb(COLORS["step"]),
            outline=hex_to_rgb(COLORS["step_border"]),
            radius=CARD_RADIUS,
            outline_width=2,
        )
        # Title bar
        draw_rounded_rect(
            draw,
            (x, y, x + step_w, y + 50),
            fill=hex_to_rgb(COLORS["header_bg"]),
            radius=CARD_RADIUS,
        )
        # Patch bottom corners of title bar
        draw.rectangle((x, y + 35, x + step_w, y + 50), fill=hex_to_rgb(COLORS["header_bg"]))

        # Title
        title_text = f"{step['icon']}  {step['title']}"
        draw.text((x + 20, y + 12), title_text, font=font_heading, fill=hex_to_rgb(COLORS["text"]))

        # Subtitle
        draw.text((x + 20, y + 55), step["subtitle"], font=font_body, fill=hex_to_rgb(COLORS["loop_arrow"]))

        # Bullet items
        for j, item in enumerate(step["items"]):
            iy = y + 85 + j * 28
            draw.text((x + 30, iy), "•", font=font_body, fill=hex_to_rgb(COLORS["step_border"]))
            draw.text((x + 50, iy), item, font=font_small, fill=hex_to_rgb(COLORS["subtext"]))

    # === ARROWS between steps ===
    arrow_color = hex_to_rgb(COLORS["arrow"])
    loop_color = hex_to_rgb(COLORS["loop_arrow"])

    # Row 1: Step 1 → Step 2 → Step 3
    for i in range(2):
        sx = step_positions[i][0] + step_w
        sy = step_positions[i][1] + step_h // 2
        ex = step_positions[i + 1][0]
        ey = step_positions[i + 1][1] + step_h // 2
        draw_arrow(draw, (sx + 5, sy), (ex - 5, ey), arrow_color, width=3)

    # Step 3 → Step 4 (down — right column)
    sx = step_positions[2][0] + step_w // 2
    sy = step_positions[2][1] + step_h
    ex = step_positions[3][0] + step_w // 2
    ey = step_positions[3][1]
    draw_arrow(draw, (sx, sy + 5), (ex, ey - 5), arrow_color, width=3)

    # Row 2: Step 4 → Step 5 → Step 6 (right to left)
    for i in range(3, 5):
        sx = step_positions[i][0]
        sy = step_positions[i][1] + step_h // 2
        ex = step_positions[i + 1][0] + step_w
        ey = step_positions[i + 1][1] + step_h // 2
        draw_arrow(draw, (sx - 5, sy), (ex + 5, ey), arrow_color, width=3)

    # === LOOP-BACK ARROW (Observe → Reason) ===
    # From left side of Observe (step 5, middle of row2) going up to left side of Reason (step 2, middle of row1)
    obs_x = step_positions[4][0]  # Observe is at position 4
    obs_y = step_positions[4][1] + step_h // 2
    reason_x = step_positions[1][0]  # Reason is at position 1
    reason_y = step_positions[1][1] + step_h

    # Draw the loop arrow: left from observe, up, then right into reason
    loop_left_x = steps_start_x - 55
    points = [
        (obs_x - 5, obs_y),
        (loop_left_x, obs_y),
        (loop_left_x, reason_y - step_h // 2),
        (reason_x - 5, reason_y - step_h // 2),
    ]

    draw.line([points[0], points[1]], fill=loop_color, width=3)
    draw.line([points[1], points[2]], fill=loop_color, width=3)
    draw.line([points[2], points[3]], fill=loop_color, width=3)

    # Arrowhead pointing right into Reason
    head_size = 14
    end = points[3]
    arrow_points = [
        end,
        (end[0] - head_size, end[1] - head_size * 0.5),
        (end[0] - head_size, end[1] + head_size * 0.5),
    ]
    draw.polygon(arrow_points, fill=loop_color)

    # Loop label
    label_x = loop_left_x - 10
    label_y = (obs_y + reason_y - step_h // 2) // 2

    # Draw rotated text for the loop label
    loop_label = "Goal not met? Loop back"
    bbox = draw.textbbox((0, 0), loop_label, font=font_loop)
    lw = bbox[2] - bbox[0]
    lh = bbox[3] - bbox[1]
    txt_img = Image.new("RGBA", (lw + 20, lh + 20), (0, 0, 0, 0))
    txt_draw = ImageDraw.Draw(txt_img)
    txt_draw.text((10, 10), loop_label, font=font_loop, fill=loop_color)
    rotated = txt_img.rotate(90, expand=True, resample=Image.BICUBIC)
    paste_x = label_x - rotated.width // 2
    paste_y = label_y - rotated.height // 2
    img.paste(rotated, (paste_x, paste_y), rotated)

    # === SHORTCUT ARROW: Reason → Respond (simple task) ===
    reason_right_x = step_positions[1][0] + step_w
    reason_right_y = step_positions[1][1] + step_h
    respond_x = step_positions[5][0] + step_w // 2
    respond_top_y = step_positions[5][1]

    # Dashed line from bottom of Reason down to top of Respond
    shortcut_start = (step_positions[1][0] + step_w // 2, step_positions[1][1] + step_h)
    shortcut_end = (step_positions[5][0] + step_w // 2, step_positions[5][1])

    # Draw dashed line
    dash_len = 12
    gap_len = 8
    sx2, sy2 = shortcut_start
    ex2, ey2 = shortcut_end
    total_len = ((ex2 - sx2) ** 2 + (ey2 - sy2) ** 2) ** 0.5
    if total_len > 0:
        dx2 = (ex2 - sx2) / total_len
        dy2 = (ey2 - sy2) / total_len
        pos = 0
        while pos < total_len:
            seg_start = (sx2 + dx2 * pos, sy2 + dy2 * pos)
            seg_end_pos = min(pos + dash_len, total_len)
            seg_end = (sx2 + dx2 * seg_end_pos, sy2 + dy2 * seg_end_pos)
            draw.line([seg_start, seg_end], fill=hex_to_rgb("#27ae60"), width=2)
            pos += dash_len + gap_len

    # Arrowhead for shortcut
    draw_arrow(
        draw,
        (ex2 - dx2 * 15, ey2 - dy2 * 15),
        (ex2, ey2 - 3),
        hex_to_rgb("#27ae60"),
        width=2,
        head_size=10,
    )

    # Shortcut label
    mid_sc_x = (sx2 + ex2) // 2 + 15
    mid_sc_y = (sy2 + ey2) // 2
    draw.text((mid_sc_x, mid_sc_y - 12), "Simple task →", font=font_small, fill=hex_to_rgb("#27ae60"))
    draw.text((mid_sc_x, mid_sc_y + 8), "skip to Respond", font=font_small, fill=hex_to_rgb("#27ae60"))

    # === BOTTOM SECTION: Key Patterns ===
    patterns_y = steps_row2_y + step_h + 70
    draw_rounded_rect(
        draw,
        (60, patterns_y, WIDTH - 60, patterns_y + 290),
        fill=hex_to_rgb(COLORS["layer_bg"]),
        outline=hex_to_rgb(COLORS["layer_border"]),
        radius=16,
        outline_width=2,
    )

    text_center(
        draw,
        (WIDTH // 2, patterns_y + 25),
        "KEY PATTERNS & STRATEGIES",
        font_heading,
        hex_to_rgb(COLORS["text_dim"]),
    )

    # Pattern cards
    patterns = [
        {
            "title": "🔄  ReAct Pattern",
            "color": "#2e86c1",
            "items": ["Thought → Action → Observation", "Most common agent loop", "Interleave reasoning + tools"],
        },
        {
            "title": "👥  Multi-Agent",
            "color": "#8e44ad",
            "items": ["Coordinator delegates subtasks", "Specialist agents in parallel", "Results aggregated & reviewed"],
        },
        {
            "title": "🛑  Error Handling",
            "color": "#e74c3c",
            "items": ["Retry with backoff (max 3)", "Fallback to alternative tools", "Escalate to human if stuck"],
        },
        {
            "title": "🧠  Memory Strategy",
            "color": "#0f3460",
            "items": ["Retrieve (don't stuff) context", "Summarize old conversations", "Learn from past outcomes"],
        },
    ]

    pat_w = 520
    pat_h = 190
    pat_gap = 40
    total_pat_w = pat_w * 4 + pat_gap * 3
    pat_start_x = (WIDTH - total_pat_w) // 2
    pat_card_y = patterns_y + 55

    for i, pat in enumerate(patterns):
        px = pat_start_x + i * (pat_w + pat_gap)
        draw_rounded_rect(
            draw,
            (px, pat_card_y, px + pat_w, pat_card_y + pat_h),
            fill=hex_to_rgb(pat["color"]),
            radius=14,
        )
        draw.text((px + 18, pat_card_y + 14), pat["title"], font=font_label, fill=hex_to_rgb(COLORS["text"]))
        for j, item in enumerate(pat["items"]):
            draw.text(
                (px + 28, pat_card_y + 60 + j * 36),
                f"→  {item}",
                font=font_body,
                fill=hex_to_rgb("#dde0e3"),
            )

    # === FOOTER ===
    footer_y = HEIGHT - 50
    text_center(
        draw,
        (WIDTH // 2, footer_y),
        "An agent is a loop, not a pipeline. The reasoning engine sits at the center, repeatedly observing, thinking, acting, and checking.",
        font_subtitle,
        hex_to_rgb(COLORS["text_dim"]),
    )

    # Save
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
    os.makedirs(output_dir, exist_ok=True)

    png_path = os.path.join(output_dir, "ai-agent-architecture.png")
    img.save(png_path, "PNG", quality=95)
    print(f"Generated: {png_path}")

    # Also save a smaller version for README embedding
    small = img.resize((1200, 1000), Image.LANCZOS)
    small_path = os.path.join(output_dir, "ai-agent-architecture-small.png")
    small.save(small_path, "PNG", quality=90)
    print(f"Generated: {small_path}")


if __name__ == "__main__":
    main()
