onerror {quit -f}
vlib work
vlog -work work P1049.vo
vlog -work work P1049.vt
vsim -novopt -c -t 1ps -L cycloneiv_ver -L altera_ver -L altera_mf_ver -L 220model_ver -L sgate work.P1049_vlg_vec_tst
vcd file -direction P1049.msim.vcd
vcd add -internal P1049_vlg_vec_tst/*
vcd add -internal P1049_vlg_vec_tst/i1/*
add wave /*
run -all
