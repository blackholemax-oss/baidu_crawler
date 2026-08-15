from .crawler import crawl_baidu_images

def climb_image(photo_type, photo_num):
    crawl_baidu_images(photo_type, int(photo_num))

__all__ = ['crawl_baidu_images', 'climb_image']