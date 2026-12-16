import {loadFont} from '@remotion/google-fonts/Poppins';

// Poppins tebal dari Google Fonts (dimuat semasa render).
export const {fontFamily} = loadFont('normal', {
  weights: ['600', '700', '800'],
  subsets: ['latin'],
});
