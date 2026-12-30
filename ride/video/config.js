// The 60-second montage. Edit the words, times, and cameras here, then run render.js.
// A shot runs from `at` to the next shot's `at`, in seconds. `from` is the place on the line in miles, and `mph` is how fast the train moves on screen.
// Cameras: train follows the train, spot stands beside the line, above looks down, seat looks out of a window. Pairs of numbers move from the first to the second.
export const LENGTH = 60, FPS = 30;
export const SIZES = { vertical: [1080, 1920], wide: [1920, 1080] };
export const URL = ['spencerferrier.github.io/', 'Passenger-Rail-Atlas-of-the-United-States/steuben'];
const JACKSON = { ride: 'jackson-1909', year: '1909', line: 'Fort Wayne and Jackson line' }, CARS = { ride: 'lake-james-1913', year: '1913', line: 'Lake James electric railway' }, VALLEY = { ride: 'valley-1916', year: '1916', line: 'St. Joseph Valley Railway' }, WABASH = { ride: 'wabash-1944', year: '1944', line: 'Wabash Railroad' };
export const SHOTS = [
  { at: 0, ride: 'jackson-1909', from: 18.942, mph: 25, title: 'Steuben by Rail', under: 'Four railways across one Indiana county', cam: { type: 'spot', mile: 18.978, eye: [[58, 26, 9], [48, 22, 7]], aim: [[-14, -3, 3], [-6, -4, 3]] } },
  { at: 5, map: true, title: 'Four railways, one county' },
  { at: 11, ...JACKSON, from: .32, mph: 420, text: 'The morning train leaves Ray at 8:50.', cam: { type: 'above', d: [1500, 1900], up: [.42, .5], az: [2.75, 3.1] } },
  { at: 15, ...JACKSON, from: 11.7, mph: 26, text: 'Angola raised $75,000 to bring this railroad to town.', cam: { type: 'spot', mile: 11.736, eye: [[72, 10, 6.5], [60, 9, 5.5]], aim: [[-6, -4, 4], [4, -4, 4]] } },
  { at: 19.5, ...JACKSON, from: 15.976, mph: 22, text: 'Take a window seat to Pleasant Lake.', cam: { type: 'seat', side: 1 } },
  { at: 23.5, ...JACKSON, photo: 'photos/steubenville-tower.jpg', text: 'The tower and station at Steubenville, on an old postcard.', credit: 'Charlie Whipp Collection, michiganrailroads.com' },
  { at: 27.5, ...JACKSON, dissolve: .6, from: 18.924, mph: 33, text: 'The same place, drawn from the photograph.', cam: { type: 'spot', mile: 18.978, eye: [[-40, 25, 4.4], [-37, 23, 4]], aim: [[-9, -13, 4], [-9, -12, 4]] } },
  { at: 32, ...CARS, photo: 'photos/lake-james-car-3.jpg', text: 'Electric cars began running to Lake James on July 14, 1904.', credit: 'The 1955 History of Steuben County, Indiana' },
  { at: 36, ...CARS, from: .62, mph: 15, text: 'Car number 3 was made for summer, with no walls.', cam: { type: 'train', az: [.95, .6], d: [25, 22], up: [.16, .12] } },
  { at: 40, ...CARS, from: 3.2, mph: 330, text: 'The beach was not quite four miles away.', cam: { type: 'above', d: [900, 1050], up: [.46, .4], az: [3.0, 3.3] } },
  { at: 43.5, ...VALLEY, from: 9.2, mph: 26, text: 'Herbert Bucklen made his fortune selling salve, and built this line.', cam: { type: 'train', az: [.85, .55], d: [34, 28], up: [.14, .1] } },
  { at: 47.5, ...VALLEY, from: 12.534, mph: 15, text: 'At Angola it dips under the other railroad.', cam: { type: 'train', az: [2.75, 2.95], d: [44, 38], up: [.4, .34] } },
  { at: 51, ...WABASH, from: 8.2, mph: 30, text: 'In 1944 this freight train still took passengers.', cam: { type: 'train', mid: 76, az: [2.35, 1.95], d: [52, 46], up: [.14, .11] } },
  { at: 55, ride: 'jackson-1909', from: 14.2, mph: 300, end: true, title: 'Steuben by Rail', under: 'Ride all four yourself', note: 'Drawn from maps, records, and photographs. Colors and some details are imagined.', cam: { type: 'above', d: [1500, 3600], up: [.42, .62], az: [2.7, 3.2] } },
];
