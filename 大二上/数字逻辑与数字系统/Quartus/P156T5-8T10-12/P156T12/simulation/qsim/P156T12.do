onerror {quit -f}
vlib work
vlog -work work P156T12.vo
vlog -work work P156T12.vt
vsim -novopt -c -t 1ps -L cycloneiv_ver -L altera_ver -L altera_mf_ver -L 220model_ver -L sgate work.P156T12_vlg_vec_tst
vcd file -direction P156T12.msim.vcd
vcd add -internal P156T12_vlg_vec_tst/*
vcd add -internal P156T12_vlg_vec_tst/i1/*
add wave /*
run -all
