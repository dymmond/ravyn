from lilya.middleware.clickjacking import XFrameOptionsMiddleware as LilyaXFrameOptionsMiddleware

from ravyn.conf import settings


class XFrameOptionsMiddleware(LilyaXFrameOptionsMiddleware):
    def get_xframe_options(self) -> str:
        """
        Get the X-Frame-Options value from the settings.

        Returns:
            str: The X-Frame-Options value.
        """
        x_frame_options = getattr(settings, "x_frame_options", None)
        if x_frame_options is not None:
            return str(x_frame_options).upper()
        return "DENY"
