#Requires -Version 5.1
<#
.SYNOPSIS
Read-only external disk inventory for future TitanOS testing.
.DESCRIPTION
Prints disk metadata and partitions; does NOT format, partition, mount,
initialize, offline, flash, erase, or otherwise modify storage.
Do not interpret this output as approval to change a roommate's SSD.
#>
[CmdletBinding()]
param()
$ErrorActionPreference = "Stop"
Write-Host "TitanOS external storage preflight - READ ONLY"
Write-Host "No operation in this script changes any drive."
Write-Host ""
$disks = @(Get-Disk | Sort-Object Number)
if ($disks.Count -eq 0) {
    Write-Host "No disks returned by Windows storage API."
    exit 1
}
$disks |
    Select-Object Number, FriendlyName, BusType,
        @{Name="SizeGiB";Expression={[math]::Round($_.Size / 1GB, 2)}},
        PartitionStyle, OperationalStatus, IsSystem, IsBoot |
    Format-Table -AutoSize

$external = @($disks | Where-Object { $_.BusType -eq "USB" })
Write-Host ""
if ($external.Count -eq 0) {
    Write-Host "No external USB disk detected by Windows."
} else {
    Write-Host "External USB disk(s) detected. Identify model, capacity and owner first:"
    foreach ($disk in $external) {
        Write-Host ""
        Write-Host ("Disk {0}: {1} - {2:N2} GiB" -f $disk.Number, $disk.FriendlyName, ($disk.Size / 1GB))
        Get-Partition -DiskNumber $disk.Number -ErrorAction SilentlyContinue |
            Select-Object PartitionNumber, DriveLetter, Type,
                @{Name="SizeGiB";Expression={[math]::Round($_.Size / 1GB, 2)}} |
            Format-Table -AutoSize
    }
}
Write-Host ""
Write-Host "STOP: No storage actions authorized. Verify backup and explicit owner's consent."
