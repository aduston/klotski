import math

def generate_rounded_rect_path(x, y, width, height, radius, offset=0):
    """
    Generates an SVG path data string for a rounded rectangle.
    
    Args:
        x, y: Top-left corner of the bounding box (before offset).
        width, height: Dimensions of the rectangle (before offset).
        radius: Corner radius.
        offset: Offset to apply to the path (positive for outward/expansion, negative for inward/shrinkage).
                This is used for kerf compensation.
                
    Returns:
        String containing the SVG path data (d attribute).
    """
    # Adjust dimensions for offset
    # If offset is positive (expand), x/y move left/up, w/h increase.
    # If offset is negative (shrink), x/y move right/down, w/h decrease.
    
    adj_x = x - offset
    adj_y = y - offset
    adj_w = width + 2 * offset
    adj_h = height + 2 * offset
    adj_r = radius + offset # Radius also grows/shrinks
    
    # Ensure radius is not too large for the new dimensions
    max_r = min(adj_w, adj_h) / 2
    if adj_r > max_r:
        adj_r = max_r
    if adj_r < 0:
        adj_r = 0

    # SVG Path commands
    # Start at top-left corner (after radius)
    path = []
    
    # Move to start of top edge
    path.append(f"M {adj_x + adj_r},{adj_y}")
    
    # Top edge
    path.append(f"L {adj_x + adj_w - adj_r},{adj_y}")
    
    # Top-right corner
    if adj_r > 0:
        path.append(f"A {adj_r},{adj_r} 0 0 1 {adj_x + adj_w},{adj_y + adj_r}")
    
    # Right edge
    path.append(f"L {adj_x + adj_w},{adj_y + adj_h - adj_r}")
    
    # Bottom-right corner
    if adj_r > 0:
        path.append(f"A {adj_r},{adj_r} 0 0 1 {adj_x + adj_w - adj_r},{adj_y + adj_h}")
    
    # Bottom edge
    path.append(f"L {adj_x + adj_r},{adj_y + adj_h}")
    
    # Bottom-left corner
    if adj_r > 0:
        path.append(f"A {adj_r},{adj_r} 0 0 1 {adj_x},{adj_y + adj_h - adj_r}")
    
    # Left edge
    path.append(f"L {adj_x},{adj_y + adj_r}")
    
    # Top-left corner
    if adj_r > 0:
        path.append(f"A {adj_r},{adj_r} 0 0 1 {adj_x + adj_r},{adj_y}")
        
    path.append("Z")
    
    return " ".join(path)

def generate_svg_header(width, height):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">'

def generate_svg_footer():
    return '</svg>'

def generate_klotski_svg(filename_prefix, unit_size=25, kerf=0.1, corner_radius=2, margin=5, clearance=0.2):
    """
    Generates two SVG files for the Klotski puzzle.
    
    Args:
        filename_prefix: Prefix for output files.
        unit_size: Size of one grid unit in mm.
        kerf: Laser kerf width in mm.
        corner_radius: Radius for rounded corners in mm.
        margin: Margin between pieces in mm.
        clearance: Total clearance gap between pieces in mm. 
                   Each piece edge is shrunk by clearance/2.
    """
    
    # Calculate offsets
    # For parts (male), we expand by kerf/2 to compensate for laser beam.
    # But we also shrink by clearance/2 to allow sliding.
    # Net offset = (kerf / 2) - (clearance / 2)
    part_offset = (kerf - clearance) / 2.0
    
    # For holes (female), we shrink by kerf/2 (move edge inward into the hole).
    # Does the hole need clearance? 
    # The tray inner dimension is fixed at 4x5 units.
    # If pieces are shrunk, the hole can stay at nominal size (adjusted for kerf).
    # So hole offset = -kerf / 2.0
    hole_offset = -kerf / 2.0
    
    # --- File 1: Thick Material (1/4") ---
    # Pieces: 5x (1x2), 4x (1x1)
    
    thick_pieces = []
    
    current_x = margin
    current_y = margin
    
    # 5 Rectangles (1x2)
    w_1x2 = unit_size
    h_1x2 = unit_size * 2
    
    for i in range(5):
        path = generate_rounded_rect_path(current_x, current_y, w_1x2, h_1x2, corner_radius, part_offset)
        thick_pieces.append(path)
        current_x += w_1x2 + margin
        
    # Move to next row
    current_x = margin
    current_y += h_1x2 + margin
    
    # 4 Squares (1x1)
    w_1x1 = unit_size
    h_1x1 = unit_size
    
    for i in range(4):
        path = generate_rounded_rect_path(current_x, current_y, w_1x1, h_1x1, corner_radius, part_offset)
        thick_pieces.append(path)
        current_x += w_1x1 + margin

    # Calculate canvas size for thick file
    # Max width was 5 * (unit + margin) + margin?
    # Row 1 width: margin + 5*(w_1x2 + margin) = margin + 5*w + 5*m
    # Row 2 width: margin + 4*(w_1x1 + margin)
    canvas_w_thick = margin + 5 * (w_1x2 + margin)
    canvas_h_thick = margin + h_1x2 + margin + h_1x1 + margin
    
    with open(f"{filename_prefix}_thick.svg", "w") as f:
        f.write(generate_svg_header(canvas_w_thick, canvas_h_thick))
        f.write(f'<!-- Unit: {unit_size}mm, Kerf: {kerf}mm, Radius: {corner_radius}mm, Clearance: {clearance}mm -->\n')
        f.write('<g fill="none" stroke="red" stroke-width="0.001in">\n')
        for p in thick_pieces:
            f.write(f'  <path d="{p}" />\n')
        f.write('</g>\n')
        f.write(generate_svg_footer())
        
    print(f"Generated {filename_prefix}_thick.svg")

    # --- File 2: Thin Material (1/8") ---
    # Pieces: 1x (2x2)
    # Tray Bottom: Solid rect (4x5 units + border)
    # Tray Rim 1: Slotted (4x5 internal area with 2-unit wide slot at bottom center)
    # Tray Rim 2: Solid (4x5 internal area, no slot)
    
    thin_pieces = []
    current_x = margin
    current_y = margin
    
    # Tray Dimensions
    # Inner area is 4x5 units.
    # Border width? Let's say 1 unit border for stability? Or 0.5 unit?
    # Let's use 0.5 unit border.
    border_w = unit_size * 0.5
    tray_inner_w = unit_size * 4
    tray_inner_h = unit_size * 5
    tray_outer_w = tray_inner_w + 2 * border_w
    tray_outer_h = tray_inner_h + 2 * border_w
    
    # Tray Bottom (Solid)
    # Note: Tray Bottom is a PART. It defines the outer footprint.
    # It should match the Rim Outer dimensions.
    # Rim Outer is a PART.
    # So both get part_offset?
    # Yes.
    path = generate_rounded_rect_path(current_x, current_y, tray_outer_w, tray_outer_h, corner_radius, part_offset)
    thin_pieces.append(path)
    
    current_x += tray_outer_w + margin
    
    # Tray Rim 1 (Slotted)
    # Vertices relative to top-left of the rim bounding box
    rim_vertices = [
        (0, tray_outer_h),
        (0, 0),
        (tray_outer_w, 0),
        (tray_outer_w, tray_outer_h),
        (border_w + 3*unit_size, tray_outer_h),
        (border_w + 3*unit_size, border_w + 5*unit_size),
        (border_w + 4*unit_size, border_w + 5*unit_size),
        (border_w + 4*unit_size, border_w),
        (border_w, border_w),
        (border_w, border_w + 5*unit_size),
        (border_w + 1*unit_size, border_w + 5*unit_size),
        (border_w + 1*unit_size, tray_outer_h)
    ]
    
    # Shift to current position
    shifted_rim_vertices = [(x + current_x, y + current_y) for x, y in rim_vertices]
    
    # For the Rim, it is a PART. So we offset OUTWARD (expand material).
    # But wait, the inner hole is part of the boundary.
    # Expanding the material means the inner hole shrinks.
    # Is that what we want?
    # The inner hole should be `tray_inner_w` wide.
    # If we cut it, we want the hole to be `tray_inner_w`.
    # If we offset the polygon outward by `part_offset = (kerf - clearance)/2`:
    #   Outer edge moves out by (kerf - clearance)/2.
    #   Inner edge moves IN by (kerf - clearance)/2.
    #   So the hole becomes smaller by (kerf - clearance).
    #   Wait. We want the hole to be `tray_inner_w` + clearance?
    #   So the pieces fit inside with clearance.
    #   If pieces are shrunk, the hole can be nominal.
    #   If pieces are nominal, hole must be expanded.
    #   We shrunk the pieces by clearance/2 on each side.
    #   So piece width = unit - clearance.
    #   4 pieces width = 4*unit - 4*clearance.
    #   Hole width = 4*unit.
    #   Total gap = 4*clearance.
    #   This seems correct.
    #   However, we are using `part_offset` which includes `kerf`.
    #   If we use `part_offset` for the rim:
    #     Hole shrinks by (kerf - clearance).
    #     Cut line is at HoleEdge - (kerf - clearance)/2.
    #     Beam eats kerf/2.
    #     Resulting edge is at HoleEdge - (kerf - clearance)/2 + kerf/2 = HoleEdge + clearance/2.
    #     So the hole SHRINKS by clearance/2?
    #     Wait.
    #     Let's trace:
    #     Edge at X. Offset is `o`.
    #     Cut path at X - o. (Assuming inward offset for hole).
    #     Here `part_offset` is positive (outward for outer, inward for inner).
    #     So Inner Edge at X. Path at X + o. (Moves into the hole).
    #     Beam eats kerf/2.
    #     Result Edge = X + o - kerf/2.
    #     o = (kerf - clearance)/2.
    #     Result = X + (kerf - clearance)/2 - kerf/2 = X - clearance/2.
    #     So the hole edge moves OUTWARD (expands) by clearance/2? No, X - clearance/2 means it moves Left (if X is right wall).
    #     If X is right wall (facing left), moving Left means shrinking the hole.
    #     So the hole shrinks by clearance.
    #     This is BAD. We want the hole to be nominal (or larger).
    #     We shrunk the pieces. So the hole should be nominal.
    #     So we want Result Edge = X.
    #     So we need o - kerf/2 = 0 => o = kerf/2.
    #     So for the INNER HOLE, we should offset by `kerf/2`.
    #     But for the OUTER EDGE, we should offset by `(kerf - clearance)/2`?
    #     No, usually we treat the whole part uniformly.
    #     If we treat the Rim as a "Part", we want its outer dimensions to be correct (maybe slightly smaller for fit? No, outer doesn't matter much).
    #     But the INNER dimensions matter.
    #     If we use `part_offset = (kerf - clearance)/2`, the hole shrinks.
    #     If we want the hole to be nominal, we should use `kerf/2` for the inner edges.
    #     But our polygon offsetter uses one offset for all edges.
    #     This implies we can't use a single offset if we want different behaviors for inner vs outer.
    #     However, usually "Clearance" is applied to the mating surfaces.
    #     We applied clearance to the pieces (shrunk them).
    #     So the pieces are `Unit - Clearance`.
    #     The hole is `4*Unit`.
    #     So there is `4*Clearance` total gap.
    #     If the hole shrinks by `Clearance` (due to using the same offset), then the hole becomes `4*Unit - Clearance`.
    #     Total gap = (4*Unit - Clearance) - 4*(Unit - Clearance) = 3*Clearance.
    #     This is still positive clearance.
    #     So using `part_offset` for the Rim is acceptable, it just reduces the total gap slightly.
    #     Let's stick to `part_offset` for simplicity, as long as `kerf > clearance`.
    #     If `clearance > kerf`, then `part_offset` is negative.
    #     Path moves Inward.
    #     Outer edge shrinks. Inner edge expands (hole grows).
    #     This is also fine.
    
    thin_pieces.append(generate_offset_polygon_path(shifted_rim_vertices, part_offset, corner_radius))
    
    current_x += tray_outer_w + margin
    
    # Tray Rim 2 (Solid)
    # This is a frame: Outer Rect minus Inner Rect.
    # Inner Rect: (border, border, 4*unit, 5*unit).
    # We can define this as a polygon too.
    # Vertices (Clockwise):
    # (0,0) -> (W,0) -> (W,H) -> (0,H) -> (0,0) -> (border, border) -> (border, H-border) -> (W-border, H-border) -> (W-border, border) -> (border, border)
    # Wait, simple polygons can't self-intersect or have holes like that easily in one loop without "bridge".
    # But we can just make it a bridge.
    # Or, since it's a separate part, we can just draw two paths?
    # A laser cutter will cut both.
    # Path 1: Outer Rect (Offset Outward).
    # Path 2: Inner Rect (Offset Inward).
    # This creates a ring.
    # This is better than a complex polygon.
    
    # Outer Rect
    # Offset: part_offset (Expand)
    path_outer = generate_rounded_rect_path(current_x, current_y, tray_outer_w, tray_outer_h, corner_radius, part_offset)
    thin_pieces.append(path_outer)
    
    # Inner Rect (Hole)
    # Inner Rect is a HOLE.
    # We want the HOLE to be size `tray_inner_w`.
    # So we cut the hole.
    # Offset for hole: `hole_offset = -kerf/2`.
    # This moves the path INWARD (into the hole).
    # Beam eats kerf/2 OUTWARD (into the waste).
    # Resulting hole edge is at Nominal.
    # So we use `hole_offset` for the inner rect.
    
    inner_x = current_x + border_w
    inner_y = current_y + border_w
    path_inner = generate_rounded_rect_path(inner_x, inner_y, tray_inner_w, tray_inner_h, corner_radius, hole_offset)
    thin_pieces.append(path_inner)
    
    # 1 Large Square (2x2) - NESTED inside Tray Rim 2
    # Inner hole is 4x5 units. Piece is 2x2 units.
    # Center it in the hole.
    # Hole Center X = inner_x + tray_inner_w / 2
    # Hole Center Y = inner_y + tray_inner_h / 2
    # Piece W/H = w_2x2, h_2x2
    # Piece X = Hole Center X - w_2x2 / 2
    # Piece Y = Hole Center Y - h_2x2 / 2
    
    w_2x2 = unit_size * 2
    h_2x2 = unit_size * 2
    
    piece_x = inner_x + (tray_inner_w - w_2x2) / 2
    piece_y = inner_y + (tray_inner_h - h_2x2) / 2
    
    path_2x2 = generate_rounded_rect_path(piece_x, piece_y, w_2x2, h_2x2, corner_radius, part_offset)
    thin_pieces.append(path_2x2)
    
    canvas_w_thin = current_x + tray_outer_w + margin
    canvas_h_thin = margin + tray_outer_h + margin
    
    with open(f"{filename_prefix}_thin.svg", "w") as f:
        f.write(generate_svg_header(canvas_w_thin, canvas_h_thin))
        f.write(f'<!-- Unit: {unit_size}mm, Kerf: {kerf}mm, Radius: {corner_radius}mm, Clearance: {clearance}mm -->\n')
        f.write('<g fill="none" stroke="red" stroke-width="0.01">\n')
        for p in thin_pieces:
            f.write(f'  <path d="{p}" />\n')
        f.write('</g>\n')
        f.write(generate_svg_footer())

    print(f"Generated {filename_prefix}_thin.svg")

def check_fit(unit_size=25, kerf=0.1, clearance=0.2):
    """
    Calculates and prints the fit dimensions.
    """
    print(f"--- Fit Check (Unit: {unit_size}, Kerf: {kerf}, Clearance: {clearance}) ---")
    
    # Piece Dimensions
    # Nominal: unit
    # Cut Path Offset: (kerf - clearance)/2
    # Resulting Part Size = Nominal + 2 * Offset - Kerf
    # = Nominal + (kerf - clearance) - Kerf
    # = Nominal - clearance
    piece_size = unit_size - clearance
    print(f"Piece Size (1x1): {piece_size:.4f} mm")
    
    # 4 Pieces in a row
    total_pieces_width = 4 * piece_size
    print(f"4 Pieces Width: {total_pieces_width:.4f} mm")
    
    # Tray Inner Width
    # Nominal: 4 * unit
    # Rim Inner Cut (Solid Rim):
    # Path Offset: -kerf/2
    # Resulting Hole Size = Nominal - 2 * Offset + Kerf
    # = Nominal - 2*(-kerf/2) + Kerf = Nominal + Kerf + Kerf?
    # Wait.
    # Hole Path: Inward by kerf/2.
    # Beam: Width kerf. Centered on path.
    # Eats kerf/2 inside (waste), kerf/2 outside (part).
    # Wait. If path is Inward (inside the nominal hole).
    # The "Part" is outside. The "Waste" is inside.
    # Beam eats kerf/2 from the Part (relative to path).
    # Path is at Nominal - kerf/2.
    # Edge is at Path + kerf/2 (if eating away from center? No).
    # Let's visualize.
    # Nominal Line: |
    # Path Line:    | (shifted left/in by kerf/2)
    # Beam:       [|] (centered on Path)
    # Right edge of beam is at Path + kerf/2 = Nominal.
    # So the Part Edge is at Nominal.
    # So the Hole Size is Nominal.
    tray_width = 4 * unit_size
    print(f"Tray Inner Width: {tray_width:.4f} mm")
    
    # Total Gap
    gap = tray_width - total_pieces_width
    print(f"Total Gap (4 pieces): {gap:.4f} mm")
    print(f"Gap per piece: {gap/4:.4f} mm")
    
    if gap <= 0:
        print("WARNING: Interference or zero gap!")
    else:
        print("Fit: OK (Loose)")

def generate_offset_polygon_path(vertices, offset, radius):
    """
    Generates path for a polygon with offset and rounded corners.
    Assumes axis-aligned edges and clockwise winding.
    """
    # 1. Offset segments
    # 2. Find new vertices
    # 3. Round corners
    
    n = len(vertices)
    new_verts = []
    
    # Compute normals and shifted lines
    lines = []
    for i in range(n):
        p1 = vertices[i]
        p2 = vertices[(i + 1) % n]
        
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = math.hypot(dx, dy)
        
        if length == 0: continue
        
        # Normal vector (rotated 90 deg counter-clockwise? No, we want Outward).
        # If CW winding:
        # Right is Outward.
        # Vector (dx, dy). Right normal is (-dy, dx).
        # Check: (0,H)->(0,0) is (0, -H). Normal (H, 0) -> Positive X.
        # Wait. (0,H) is bottom-left. (0,0) is top-left.
        # That's UP.
        # Inside is to the Right. Outside is to the Left.
        # So we want Normal pointing Left (-X).
        # Vector (0, -H). Right Normal (-(-H), 0) = (H, 0) -> Right.
        # So Right Normal points INSIDE.
        # So we want Left Normal.
        # Left Normal of (dx, dy) is (dy, -dx).
        # Check: (0, -H) -> (-H, 0). Left. Correct.
        
        nx = dy / length
        ny = -dx / length
        
        # Shift line
        # Point on line: p1 + normal * offset
        ox = p1[0] + nx * offset
        oy = p1[1] + ny * offset
        
        lines.append({'p': (ox, oy), 'dir': (dx/length, dy/length)})

    # Intersect lines to find new vertices
    m = len(lines)
    for i in range(m):
        l1 = lines[i]
        l2 = lines[(i + 1) % m]
        
        # Intersect l1 and l2
        # L1: P1 + t * D1
        # L2: P2 + u * D2
        # P1 + t*D1 = P2 + u*D2
        # t*D1 - u*D2 = P2 - P1
        # Solve for t
        
        p1 = l1['p']
        d1 = l1['dir']
        p2 = l2['p']
        d2 = l2['dir']
        
        # Cross product 2D: a x b = ax*by - ay*bx
        det = d1[0] * d2[1] - d1[1] * d2[0]
        
        if abs(det) < 1e-9:
            # Parallel lines, shouldn't happen in this geometry
            new_verts.append(p2) 
            continue
            
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        
        # t = (dx * d2y - dy * d2x) / det ?
        # Cramer's rule
        # | t  -u | | d1x  d2x | = | dx |
        # |       | | d1y  d2y |   | dy |
        # Wait, system is:
        # t * d1x - u * d2x = dx
        # t * d1y - u * d2y = dy
        # Det = d1x * (-d2y) - d1y * (-d2x) = -d1x*d2y + d1y*d2x = -(d1x*d2y - d1y*d2x)
        # Let's use standard line intersection formula
        
        # Intersection X = (x1*y2 - y1*x2)(x3-x4) - (x1-x2)(x3*y4 - y3*x4) / ...
        # Too complex.
        # Use t:
        # t = (dx * d2[1] - dy * d2[0]) / (d1[0] * d2[1] - d1[1] * d2[0])
        
        cross_p2_p1_d2 = dx * d2[1] - dy * d2[0]
        cross_d1_d2 = d1[0] * d2[1] - d1[1] * d2[0]
        
        t = cross_p2_p1_d2 / cross_d1_d2
        
        int_x = p1[0] + t * d1[0]
        int_y = p1[1] + t * d1[1]
        
        new_verts.append((int_x, int_y))

    # Generate Path with Rounding
    path = []
    
    for i in range(m):
        curr_v = new_verts[i]
        prev_v = new_verts[(i - 1) % m]
        next_v = new_verts[(i + 1) % m]
        
        # Vector from prev to curr
        v1x = curr_v[0] - prev_v[0]
        v1y = curr_v[1] - prev_v[1]
        len1 = math.hypot(v1x, v1y)
        
        # Vector from curr to next
        v2x = next_v[0] - curr_v[0]
        v2y = next_v[1] - curr_v[1]
        len2 = math.hypot(v2x, v2y)
        
        # Effective radius
        # Cannot be larger than half the segment length
        r = radius
        if r > len1 / 2: r = len1 / 2
        if r > len2 / 2: r = len2 / 2
        
        # Start of arc (on incoming edge)
        start_x = curr_v[0] - (v1x / len1) * r
        start_y = curr_v[1] - (v1y / len1) * r
        
        # End of arc (on outgoing edge)
        end_x = curr_v[0] + (v2x / len2) * r
        end_y = curr_v[1] + (v2y / len2) * r
        
        if i == 0:
            path.append(f"M {start_x},{start_y}")
        else:
            path.append(f"L {start_x},{start_y}")
            
        # Arc
        # Sweep flag?
        # Check cross product of v1 and v2
        cross = v1x * v2y - v1y * v2x
        # If cross > 0, it's a right turn (CW). Sweep = 1.
        # If cross < 0, it's a left turn (CCW). Sweep = 0.
        # Wait, SVG coordinate system: Y is down.
        # Right turn (CW) in screen coords:
        # V1 = (1, 0) [Right]. V2 = (0, 1) [Down].
        # Cross = 1*1 - 0 = 1 > 0.
        # So CW is Cross > 0.
        sweep = 1 if cross > 0 else 0
        
        path.append(f"A {r},{r} 0 0 {sweep} {end_x},{end_y}")
        
    path.append("Z")
    return " ".join(path)

if __name__ == "__main__":
    generate_klotski_svg("klotski")
