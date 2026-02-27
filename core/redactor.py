import cv2


class PrivacyRedactor:

    def redact_image(self, img_np, pii_data, faces):

        img = img_np.copy()
        height, width = img.shape[:2]

        # Blur PII
        for item in pii_data:

            x, y, w, h = item["box"]

            x = max(0, x)
            y = max(0, y)
            x2 = min(width, x + w)
            y2 = min(height, y + h)

            roi = img[y:y2, x:x2]

            if roi.size > 0:
                blurred = cv2.GaussianBlur(roi, (51, 51), 30)
                img[y:y2, x:x2] = blurred

        # Blur Faces
        for (x, y, w, h) in faces:

            x = max(0, x)
            y = max(0, y)
            x2 = min(width, x + w)
            y2 = min(height, y + h)

            roi = img[y:y2, x:x2]

            if roi.size > 0:
                blurred = cv2.GaussianBlur(roi, (51, 51), 30)
                img[y:y2, x:x2] = blurred

        return img