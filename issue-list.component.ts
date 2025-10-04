constructor(private issueService: IssueService) {}

import { MatDrawer } from '@angular/material/sidenav'; 
import { Issue } from '../issue.service'; // Import your Issue interface
// ...
selectedIssueJson: string = '';
// ...

import { MatDialog } from '@angular/material/dialog';
import { IssueFormComponent } from '../issue-form/issue-form.component'; // Import the new component
// ...
constructor(private issueService: IssueService, private dialog: MatDialog) {}
openIssueForm(issueToEdit?: Issue): void {
  const dialogRef = this.dialog.open(IssueFormComponent, {
    width: '500px', // Set a fixed width for the modal
    data: issueToEdit || null // Pass the issue object if editing, or null for creating
  });

  // Subscribe to the dialog closing event. The form component will pass 'true' on success.
  dialogRef.afterClosed().subscribe(result => {
    if (result === true) {
      this.loadIssues(); // Reload the issue list to show the new/updated data
    }
  });
}


showDetails(issue: Issue, drawer: MatDrawer): void {
  // JSON.stringify(object, replacer, space) is used to format the JSON nicely
  this.selectedIssueJson = JSON.stringify(issue, null, 2); 
  drawer.open(); // Programmatically opens the drawer
}

dataSource: any[] = []; // The list of issues shown in the table
totalIssues: number = 0;
currentPage: number = 1;
searchTerm: string = '';
statusFilter: string = ''; 
sortBy: string = 'updatedAt';
sortDir: string = 'desc';

loadIssues(): void {
  const params = {
    page: this.currentPage, 
    pageSize: 10, // Or whatever page size you use
    search: this.searchTerm,
    status: this.statusFilter,
    sort_by: this.sortBy,
    sort_dir: this.sortDir
  };

  this.issueService.getIssues(params).subscribe(response => {
    this.dataSource = response.data;
    this.totalIssues = response.total;
  });
}
ngOnInit(): void {
  this.loadIssues();
}

onFilterChange(): void {
  this.currentPage = 1; // Always reset to page 1 on a new filter/search
  this.loadIssues();
}

