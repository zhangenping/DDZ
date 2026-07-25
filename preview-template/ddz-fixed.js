(function () {
    function apply() {
        try {
            if (typeof cc !== 'undefined' && cc.view && cc.ResolutionPolicy) {
                cc.view.setDesignResolutionSize(1920, 1080, cc.ResolutionPolicy.SHOW_ALL);
            }
        } catch (e) {}
    }
    window.addEventListener('DOMContentLoaded', apply);
    window.addEventListener('load', function () {
        apply();
        setTimeout(apply, 100);
        setTimeout(apply, 500);
    });
})();
