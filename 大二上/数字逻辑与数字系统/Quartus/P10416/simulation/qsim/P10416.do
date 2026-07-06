onerror {quit -f}
vlib work
vlog -work work P10416.vo
vlog -work work P10416.vt
vsim -novopt -c -t 1ps -L cycloneiv_ver -L altera_ver -L altera_mf_ver -L 220model_ver -L sgate work.P10416_vlg_vec_tst
vcd file -direction P10416.msim.vcd
vcd add -internal P10416_vlg_vec_tst/*
vcd add -internal P10416_vlg_vec_tst/i1/*
add wave /*
run -all
