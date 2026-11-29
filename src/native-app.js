import { App } from '@capacitor/app';

const LIVE_TESTING_ENABLED = __MILKSCALE_LIVE_TESTING__;
const LIVE_BUNDLE_VERSION = __MILKSCALE_LIVE_VERSION__;
const LIVE_VERSION_URL = 'https://raw.githubusercontent.com/milkscaleapp/milk-scale-app/live-testing/version.json';
const LIVE_INDEX_URL = 'https://raw.githubusercontent.com/milkscaleapp/milk-scale-app/live-testing/index.html';

window.MilkScaleNativeApp = App;

async function checkLiveBundleVersion() {
  if (!LIVE_TESTING_ENABLED || !window.Capacitor?.isNativePlatform?.()) return;
  try {
    const response = await fetch(LIVE_VERSION_URL + '?check=' + Date.now(), { cache: 'no-store' });
    if (!response.ok) return;
    const latest = (await response.json())?.version;
    if (!latest || latest === LIVE_BUNDLE_VERSION) return;

    const currentUrl = new URL(window.location.href);
    if (currentUrl.searchParams.get('liveVersion') === latest) return;
    currentUrl.searchParams.set('liveVersion', latest);
    const target = new URL(LIVE_INDEX_URL);
    target.search = currentUrl.search;
    window.location.replace(target.toString());
  } catch (error) {
    // Keep the last loaded bundle available if the network is temporarily unavailable.
    console.warn('Milk Scale live update check:', error?.message || error);
  }
}

if (window.Capacitor?.isNativePlatform?.()) {
  App.addListener('backButton', () => {
    if (typeof window.handleAppBack === 'function') {
      window.handleAppBack();
    } else {
      App.exitApp();
    }
  }).catch(error => console.warn('Native back listener:', error));

  App.addListener('appStateChange', ({ isActive }) => {
    if (isActive) {
      checkLiveBundleVersion();
      if (typeof window.refreshActiveFilePresence === 'function') {
        window.refreshActiveFilePresence().catch(error => console.warn('File refresh:', error));
      }
    }
  }).catch(error => console.warn('Native app state listener:', error));

  if (LIVE_TESTING_ENABLED) {
    checkLiveBundleVersion();
    window.setInterval(checkLiveBundleVersion, 45000);
    window.MilkScaleLiveUpdate = { check: checkLiveBundleVersion, version: LIVE_BUNDLE_VERSION };
  }
}
