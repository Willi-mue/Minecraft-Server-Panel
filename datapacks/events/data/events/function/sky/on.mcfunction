# Red sky: the timeline events:blood_sky hangs on a clock of its own: 0..200 fade in, red until 100000,
# faded out at 100100, normal sky ever after. Own file: the clock only exists after a server restart with
# the pack on, until then just this function fails to load and the blood moon runs without red sky.
schedule clear events:sky/clear
time of events:blood_moon set 0
