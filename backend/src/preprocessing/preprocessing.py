import cv2
import numpy as np

from env import (
    SS_BACKEND_PREPROCESSING_SHRINK,
)
from logger.logger import LOGGER

# Extract the Sudoku grid from the image
def extract_grid(image):

    # Gray and threshold
    LOGGER.debug("Preprocessing image for contour detection.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 2)

    # Find contours
    LOGGER.debug("Finding contours.")
    contours, _ = cv2.findContours(
        gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    # Select the largest contour
    contour = max(contours, key=cv2.contourArea)

    # Get rotated rect
    LOGGER.debug("Getting rotated rectangle from contour.")
    rectangle = cv2.minAreaRect(contour)
    box = cv2.boxPoints(rectangle)
    box = np.float32(box)

    # Order points
    points = box[np.argsort(box[:, 0])]

    left = points[:2]
    right = points[2:]

    left = left[np.argsort(left[:, 1])]
    right = right[np.argsort(right[:, 1])]

    points = np.array([left[0], right[0], right[1], left[1]], dtype="float32")

    # Get width and height
    (w, h) = rectangle[1]
    w, h = int(w), int(h)

    # Destination points
    dst = np.array([
        [0, 0],
        [w-1, 0],
        [w-1, h-1],
        [0, h-1]
    ], dtype="float32")

    # Align the image
    LOGGER.debug("Applying perspective transform to extract grid.")
    perspective_transform = cv2.getPerspectiveTransform(points, dst)
    image = cv2.warpPerspective(image, perspective_transform, (w, h))

    return image

# Extract a single line (horizontal or vertical) using dynamic programming
def extract_line(img, direction):

    # Compute cost map
    LOGGER.debug(f"Computing cost map for {direction} line extraction.")
    center_map = cv2.distanceTransform((img > 0).astype(np.uint8), cv2.DIST_L2, 3)
    center_map = center_map / center_map.max()
    pixel_cost = (255 - img).astype(np.float32) + (1 - center_map) * 50

    # Transpose for horizontal lines
    LOGGER.debug(f"Transposing cost map for horizontal line extraction.")
    if direction == "horizontal":
        pixel_cost = pixel_cost.T

    # Dynamic programming to find the optimal path
    LOGGER.debug(f"Applying dynamic programming for {direction} line extraction.")
    h, w = pixel_cost.shape

    cumulative_cost = pixel_cost[0].copy()
    parent = np.zeros((h, w), dtype=np.int32)

    left  = np.empty(w, dtype=np.float32)
    right = np.empty(w, dtype=np.float32)

    for y in range(1, h):
        prev = cumulative_cost

        # Initialize left, mid, right
        left[0]    = 1e9
        left[1:]   = prev[:-1] + 200
        mid        = prev
        right[:-1] = prev[1:] + 200
        right[-1]  = 1e9

        # Best choice
        best_choice = (right < np.minimum(left, mid)) * 2 + (mid < left)

        # Update cumulative_cost
        cumulative_cost = pixel_cost[y] + np.minimum(np.minimum(left, mid), right)

        # Update parent
        parent[y] = np.arange(w) + (best_choice - 1)

    # Backtracking to find the line
    LOGGER.debug(f"Backtracking to extract the {direction} line.")

    x = np.argmin(cumulative_cost)
    line = []
    for y in reversed(range(h)):
        line.append((x, y))
        x = parent[y, x]
        x = max(0, min(w-1, x))
    line.reverse()

    # Adjust line for horizontal direction
    LOGGER.debug(f"Transforming line coordinates for {direction} direction.")
    if direction == "horizontal":
        line = [(y, x) for (x, y) in line]

    return line

# Extract horizontal and vertical lines from the Sudoku grid
def extract_lines(image):

    h, w = image.shape[:2]

    # Gray and threshold
    LOGGER.debug("Preprocessing image for line extraction.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 2)

    # Initialize lines list
    horizontal_lines = []
    vertical_lines = []

    # Extract horizontal lines
    LOGGER.debug("Extracting horizontal lines.")
    horizontal = gray.copy()
    h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 1))
    horizontal = cv2.morphologyEx(horizontal, cv2.MORPH_OPEN, h_kernel)

    for i in range(10):
        # Extract horizontal line
        line = extract_line(horizontal, "horizontal")
        horizontal_lines.append(line)

        # Remove the extracted line from the image
        line = np.array(line, dtype=np.int32).reshape((-1,1,2))
        cv2.polylines(horizontal, [line], isClosed=False, color=0, thickness=h // 20)

    # Extract vertical lines
    LOGGER.debug("Extracting vertical lines.")
    vertical = gray.copy()
    v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 11))
    vertical = cv2.morphologyEx(vertical, cv2.MORPH_OPEN, v_kernel)

    for i in range(10):
        # Extract vertical line
        line = extract_line(vertical, "vertical")
        vertical_lines.append(line)

        # Remove the extracted line from the image
        line = np.array(line, dtype=np.int32).reshape((-1,1,2))
        cv2.polylines(vertical, [line], isClosed=False, color=0, thickness=w // 20)

    # Order lines
    LOGGER.debug("Ordering extracted lines.")
    horizontal_lines = sorted(horizontal_lines, key=lambda line: np.mean([p[1] for p in line]))
    vertical_lines   = sorted(vertical_lines,   key=lambda line: np.mean([p[0] for p in line]))

    return horizontal_lines, vertical_lines

# Find intersections between horizontal and vertical lines
def find_intersections(horizontal_lines, vertical_lines):

    # Initialize intersections array
    LOGGER.debug("Finding intersections between horizontal and vertical lines.")
    intersections = [[None for _ in range(10)] for _ in range(10)]

    # Get intersections
    for i in range(10):
        for j in range(10):
            xh = np.array([p[0] for p in horizontal_lines[i]])
            yh = np.array([p[1] for p in horizontal_lines[i]])

            xv = np.array([p[0] for p in vertical_lines[j]])
            yv = np.array([p[1] for p in vertical_lines[j]])

            # Find intersection
            idx = np.argmin(np.abs(xh - xv[yh]))
            intersections[i][j] = (xh[idx], yh[idx])

    return intersections

# Cut the Sudoku grid into individual cells
def cut_cells(intersections, image):

    LOGGER.debug("Cutting cells from the Sudoku grid.")

    cells = []
    s = SS_BACKEND_PREPROCESSING_SHRINK

    for i in range(9):
        row = []
        for j in range(9):

            # Original points
            TL = np.array(intersections[i][j],     dtype=np.float32)
            TR = np.array(intersections[i][j+1],   dtype=np.float32)
            BR = np.array(intersections[i+1][j+1], dtype=np.float32)
            BL = np.array(intersections[i+1][j],   dtype=np.float32)

            # Shrink points towards center
            TL2 = TL + s * ((TR - TL) + (BL - TL))
            TR2 = TR + s * ((TL - TR) + (BR - TR))
            BR2 = BR + s * ((TR - BR) + (BL - BR))
            BL2 = BL + s * ((TL - BL) + (BR - BL))

            # Perspective transform
            src = np.array([TL2, TR2, BR2, BL2], dtype=np.float32)

            side = max(
                np.linalg.norm(TR2 - TL2),
                np.linalg.norm(BR2 - TR2),
                np.linalg.norm(BL2 - BR2),
                np.linalg.norm(TL2 - BL2),
            )

            dst = np.array([
                [0, 0],
                [side - 1, 0],
                [side - 1, side - 1],
                [0, side - 1]
            ], dtype=np.float32)

            M = cv2.getPerspectiveTransform(src, dst)
            cell = cv2.warpPerspective(image, M, (int(side), int(side)))

            row.append(cell)

        cells.append(row)

    return cells

# Preprocess individual cell image for standard digit recognition
def preprocess_cell_standard(cell):

    LOGGER.debug("Preprocessing cell for standard digit recognition.")

    # Resize to standard size
    cell = cv2.cvtColor(cell, cv2.COLOR_BGR2GRAY)
    cell = cell.astype(np.float32)

    # Invert colors
    cell = 255.0 - cell

    return cell

def preprocess_cells_standard(cells):
    LOGGER.debug("Preprocessing cells for standard digit recognition.")
    return [preprocess_cell_standard(cell) for cell in cells]

# Preprocess individual cell image for digit recognition
def preprocess_cell_digit(cell):

    LOGGER.debug("Preprocessing cell for digit recognition.")

    # Normalize to find principal component
    LOGGER.debug("Normalizing cell to find principal component.")
    cell_principal = cell.astype(np.float32)
    vmin = np.percentile(cell_principal, 5)
    vmax = np.percentile(cell_principal, 95)

    if vmax - vmin < 1e-5:
        return np.zeros((280, 280), dtype=np.uint8)

    cell_principal = (cell_principal - vmin) / (vmax - vmin)
    cell_principal = cell_principal.clip(0, 1)
    cell_principal = (cell_principal * 255).astype(np.uint8)

    # Apply Otsu's thresholding
    cell_principal = cv2.threshold(cell_principal, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    # Connected components to isolate the digit
    LOGGER.debug("Applying connected components to isolate the digit.")
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(cell_principal)

    # If no components found except background
    if num_labels <= 1:
        return np.zeros((280, 280), dtype=np.uint8)

    # Find largest component
    idx = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    cell_principal = (labels == idx).astype(np.uint8) * 255

    # Crop to bounding box
    LOGGER.debug("Cropping cell to bounding box of the digit.")
    w, h = cell_principal.shape
    ys, xs = np.where(cell_principal == 255)
    ys_min, ys_max = max(0, ys.min()), min(w - 1, ys.max() + 1)
    xs_min, xs_max = max(0, xs.min()), min(h - 1, xs.max() + 1)
    cell = cell[ys_min:ys_max, xs_min:xs_max]

    # Normalize cropped cell
    LOGGER.debug("Normalizing cropped cell.")
    cell = cell.astype(np.float32)
    vmin = np.percentile(cell, 5)
    vmax = np.percentile(cell, 95)

    if vmax - vmin < 1e-5:
        return np.zeros((280, 280), dtype=np.uint8)

    cell = (cell - vmin) / (vmax - vmin)
    cell = cell.clip(0, 1)
    cell = (cell * 255).astype(np.uint8)

    # Pad borders
    LOGGER.debug("Padding cell borders.")
    cell = cv2.copyMakeBorder(cell, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0)

    # Compute gradient magnitude
    LOGGER.debug("Computing gradient magnitude for sharpening.")
    gx = cv2.Sobel(cell, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(cell, cv2.CV_32F, 0, 1, ksize=3)
    magnitude = cv2.magnitude(gx, gy)

    # Normalize magnitude
    LOGGER.debug("Normalizing gradient magnitude.")
    vmin = np.percentile(magnitude, 5)
    vmax = np.percentile(magnitude, 95)

    if vmax - vmin < 1e-5:
        return np.zeros((280, 280), dtype=np.uint8)

    magnitude = (magnitude - vmin) / (vmax - vmin)
    magnitude = magnitude.clip(0, 1)
    magnitude = (magnitude * 255).astype(np.uint8)

    # Compute laplacian for sharpening
    LOGGER.debug("Computing Laplacian for sharpening.")
    laplacian = cv2.Laplacian(cell, cv2.CV_32F)
    laplacian[laplacian < 0] = 0
    laplacian = cv2.normalize(laplacian, None, 0, 255, cv2.NORM_MINMAX)

    # Convert to float for processing
    cell = cell.astype(np.float32)
    magnitude = magnitude.astype(np.float32)
    laplacian = laplacian.astype(np.float32)

    # Sharpening cell
    LOGGER.debug("Applying sharpening to the cell.")
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
    cell = cv2.filter2D(cell, -1, kernel)
    cell = cell.clip(0, 255)

    # Subtract magnitude and laplacian
    LOGGER.debug("Subtracting gradient magnitude and Laplacian from the cell.")
    cell = cell - magnitude - laplacian
    cell = cell.clip(0, 255)
    cell = cell.astype(np.uint8)

    # Binarize
    LOGGER.debug("Binarizing the cell.")
    cell = cv2.threshold(cell, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    # Resize to 280x280
    LOGGER.debug("Resizing cell to 280x280.")
    cell = cv2.resize(cell, (280, 280), interpolation=cv2.INTER_AREA)

    return cell

# Preprocess multiple cell images for digit recognition
def preprocess_cells_digit(cells):
    LOGGER.debug("Preprocessing cells for digit recognition.")
    return [preprocess_cell_digit(cell) for cell in cells]

# Preprocess individual cell image for blank detection
def preprocess_cell_blank(cell):

    LOGGER.debug("Preprocessing cell for blank detection.")

    # Resize to standard size
    LOGGER.debug("Resizing cell for blank detection.")
    cell = cv2.resize(cell, (28, 28), interpolation=cv2.INTER_AREA)

    # Convert to grayscale
    LOGGER.debug("Converting cell to grayscale for blank detection.")
    cell = cv2.cvtColor(cell, cv2.COLOR_BGR2GRAY)
    cell = 255.0 - cell

    LOGGER.debug("Removing background and enhancing edges for blank detection.")
    cell = cell - np.mean(cell)
    cell = cell.clip(0, 255)

    # Gaussian blur
    LOGGER.debug("Applying Gaussian blur for blank detection.")
    cell = cv2.GaussianBlur(cell, (5, 5), 1)

    # Compute gradient magnitude
    LOGGER.debug("Computing gradient magnitude for blank detection.")
    cell = cell.astype(np.float32)

    fx = cv2.Sobel(cell, cv2.CV_32F, 1, 0, ksize=3)
    fy = cv2.Sobel(cell, cv2.CV_32F, 0, 1, ksize=3)
    
    cell = cv2.magnitude(fx, fy)

    cell = cell.astype(np.uint8)
    cell = cell.clip(0, 255)

    # Binarize
    LOGGER.debug("Binarizing cell for blank detection.")
    cell = cv2.threshold(cell, 32, 255, cv2.THRESH_BINARY)[1]

    return cell

# Preprocess multiple cell images for blank detection
def preprocess_cells_blank(cells):
    return [preprocess_cell_blank(cell) for cell in cells]

# Get cells from image
def get_cells(image):
    # Extract grid
    LOGGER.info("Extracting Sudoku grid from image.")
    image = extract_grid(image)

    # Extract lines
    LOGGER.info("Extracting lines from Sudoku grid.")
    horizontal_lines, vertical_lines = extract_lines(image)

    # Find intersections
    LOGGER.info("Finding intersections of lines.")
    intersections = find_intersections(horizontal_lines, vertical_lines)
    
    # Cut cells
    LOGGER.info("Cutting cells from Sudoku grid.")
    cells = cut_cells(intersections, image)

    return cells