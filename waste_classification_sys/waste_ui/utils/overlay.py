import cv2
import numpy as np

def draw_masks(image, mask, color, alpha=0.4):
    """
    Overlay a segmentation mask on the image.

    Args:
        image (np.ndarray): Original BGR image.
        mask (np.ndarray): Binary mask (0s and 1s).
        color (tuple): Color for the mask (B, G, R).
        alpha (float): Transparency factor (0 = transparent, 1 = opaque).

    Returns:
        np.ndarray: Image with mask overlay.
    """
    if mask.ndim == 3:
        mask = mask[0]  # handle 3D mask

    # Resize mask to match image
    mask = cv2.resize(mask, (image.shape[1], image.shape[0]))
    mask = (mask > 0.5).astype(np.uint8)

    # Create a colored mask
    colored_mask = np.zeros_like(image, dtype=np.uint8)
    colored_mask[mask == 1] = color

    # Blend with the original image
    blended = cv2.addWeighted(image, 1, colored_mask, alpha, 0)

    return blended
