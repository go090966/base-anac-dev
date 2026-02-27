const configurationSwipe = {
    pagination: {
        el: '.swiper-pagination',
        clickable: true,
    },
    paginationClickable: true,
    navigation: {
        nextEl: '.swiper-button-next',
        prevEl: '.swiper-button-prev',
    },
    autoplay: 3000,
    spaceBetween: 10,
    slidesPerView: 1,
    freeMode: true,
    breakpoints: {
        // when window width is <= 499px
        500: {
            slidesPerView: 1,
            spaceBetweenSlides: 30
        },
        700: {
            slidesPerView: 2,
            spaceBetweenSlides: 30
        },
        // when window width is <= 999px
        800: {
            slidesPerView: 3,
            spaceBetweenSlides: 10
        }
    }

};

export function getConfiguration() {
    return configurationSwipe;
}

