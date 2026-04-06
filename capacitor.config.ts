import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.mo231.tbankapp',
  appName: 't-bank-journey',
  webDir: 'dist',
  server: {
    androidScheme: 'http',
    cleartext: true,
    allowNavigation: ['*.local', '*.lhr.life'] 
}
};

export default config;
