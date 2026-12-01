import { registerRootComponent } from 'expo';

// Polyfill AbortSignal.timeout for React Native / Hermes if missing
if (typeof AbortSignal !== 'undefined' && !AbortSignal.timeout) {
  AbortSignal.timeout = function (ms) {
    if (typeof AbortController !== 'undefined') {
      const controller = new AbortController();
      setTimeout(() => {
        try {
          controller.abort();
        } catch (e) {}
      }, ms);
      return controller.signal;
    }
    return null;
  };
}

import App from './App';

// registerRootComponent calls AppRegistry.registerComponent('main', () => App);
// It also ensures that whether you load the app in Expo Go or in a native build,
// the environment is set up appropriately
registerRootComponent(App);
