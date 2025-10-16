import logging


def get_logger(name) -> logging.Logger:
    logger = logging.getLogger(name)

    if not logger.hasHandlers():
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            # TODO: move to constants
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )

        handler.setFormatter(formatter)

        logger.addHandler(handler)

        # TODO: move to constants
        logger.setLevel(logging.INFO)

    return logger
